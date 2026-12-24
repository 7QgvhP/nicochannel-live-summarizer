"""summarizer: 文字起こしを Claude で日本語要約する。

要約の実行方法（バックエンド）は2つある。設定の [summarizer] backend で選ぶ。

  - "api": Claude API を直接呼ぶ。APIキーが必要で、使った分だけ課金される。
  - "cli": Claude Code (`claude -p`) を呼ぶ。APIキーは不要で、認証と利用枠は
           Claude Code のものを使う。

どちらも使えない状態のときは呼び出し側でスキップされ、文字起こしのみが保存される。
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
あなたは配信アーカイブの整理を専門とするアシスタントです。
配信者の雑談配信の文字起こしを読み、後から見返すための日本語の要約を作成します。

文字起こしは音声認識によるもので、次の特徴があります:
- 固有名詞や専門用語が誤変換されていることがある。文脈から推測できる場合は自然な表記に直してよい
- 相槌・言い直し・言い淀みが多く含まれる。要約では取り除く
- 視聴者コメントへの反応が含まれるが、コメント本文は文字起こしに現れない。
  発言から内容を推測できる場合のみ触れ、推測であることが分かる書き方にする

要約の方針:
- 事実に忠実に。文字起こしに現れない内容を創作しない
- 話題ごとにまとめ、その話題が始まるタイムスタンプを必ず添える
- 後から「あの話どこだっけ」と探せることを最優先にする
- 情報量の薄い雑談も、何を話していたかは1行で残す（丸ごと省略しない）
"""

USER_PROMPT_TEMPLATE = """\
以下は「{title}」という配信の、タイムスタンプ付き文字起こし全文です。
配信日時: {date}
配信の長さ: {duration}
{vocabulary}
これを読んで、次の構成の Markdown で要約してください。見出しの文言は変えないでください。

## 3行まとめ
配信全体を3行で。どんな雰囲気の回だったかが分かるように。

## 話題ごとの内容
話題の区切りごとに `### [HH:MM:SS] 話題名` の見出しを立て、
その下に2〜5行程度で内容を書く。話題は時系列順に並べる。

## 重要な情報・告知
今後の予定、企画の告知、視聴者への連絡など、後から参照する価値のある情報を箇条書きに。
タイムスタンプを添える。該当がなければ「特になし」と書く。

## 印象的だった場面
盛り上がった場面や記憶に残る発言を3〜5個、タイムスタンプ付きの箇条書きで。

## キーワード
この配信を検索するときに手がかりになる語を10個程度、カンマ区切りで。

---

{transcript}
"""


# モデルごとの単価（USD / 100万トークン）。入力, 出力の順。
# 公開されている標準料金で、値引き前の目安として使う。
MODEL_PRICES = {
    "claude-fable-5": (10.0, 50.0),
    "claude-opus-5": (5.0, 25.0),
    "claude-opus-4-8": (5.0, 25.0),
    "claude-opus-4-7": (5.0, 25.0),
    "claude-opus-4-6": (5.0, 25.0),
    "claude-sonnet-5": (3.0, 15.0),
    "claude-sonnet-4-6": (3.0, 15.0),
    "claude-haiku-4-5": (1.0, 5.0),
}

# 表にないモデルを指定されたときに使う単価（最上位モデル相当で高めに見積もる）
DEFAULT_PRICE = (10.0, 50.0)

# バックエンドの名前
BACKEND_API = "api"
BACKEND_CLI = "cli"

# Claude Code を呼ぶときの待ち時間の上限（秒）。
# 長時間の配信では出力も長くなるため、余裕をもたせる。
CLI_TIMEOUT_SEC = 1800

# 登録した単語をプロンプトに差し込むときの書式
VOCABULARY_TEMPLATE = """
この配信によく出てくる語の正しい表記は次のとおりです。
音声認識が違う字に変換している場合は、この表記に直してください。
ここにない語を、無理にこの一覧の語へ置き換えないでください。
{words}
"""


def _vocabulary_block(words: list[str] | None) -> str:
    """登録した単語を、プロンプトに差し込む文字列に変換する。

    単語がなければ空文字を返し、プロンプトの見た目を変えない。
    """
    cleaned = [w.strip() for w in (words or []) if w and w.strip()]
    if not cleaned:
        return ""
    listed = "\n".join(f"- {w}" for w in cleaned)
    return VOCABULARY_TEMPLATE.format(words=listed)


class SummarizerError(RuntimeError):
    """要約に関する回復不能なエラー。"""


@dataclass
class SummaryResult:
    """要約の結果。"""

    text: str
    model: str
    input_tokens: int
    output_tokens: int
    # max_tokens に達して途中で打ち切られたか
    truncated: bool = False
    # 実行側が実測のコストを返した場合の値（USD）。CLI バックエンドで入る。
    reported_cost_usd: float | None = None

    @property
    def estimated_cost_usd(self) -> float:
        """概算コスト（USD）。

        実行側が実測値を返していればそれを使う。無い場合は、応答した
        モデルの公開単価から計算する。表にないモデルでは高めの単価を使う。
        実際より安く見せて想定外の請求につながるより、多めに見積もる方が安全なため。
        """
        if self.reported_cost_usd is not None:
            return self.reported_cost_usd
        input_price, output_price = MODEL_PRICES.get(self.model, DEFAULT_PRICE)
        return (
            self.input_tokens / 1_000_000 * input_price
            + self.output_tokens / 1_000_000 * output_price
        )


class BaseSummarizer:
    """要約クライアントの共通部分。

    プロンプトの組み立てと入力の検査はここで行い、実際の生成だけを
    バックエンドごとの _generate() に任せる。
    """

    def __init__(
        self,
        model: str = "claude-opus-5",
        max_tokens: int = 8000,
        effort: str = "high",
    ) -> None:
        self.model = model
        self.max_tokens = max_tokens
        self.effort = effort

    def summarize(
        self,
        title: str,
        date: str,
        duration: str,
        transcript: str,
        vocabulary: list[str] | None = None,
    ) -> SummaryResult:
        """文字起こしから要約を生成する。

        vocabulary に単語を渡すと、正しい表記の一覧としてプロンプトに含める。
        """
        if not transcript.strip():
            raise SummarizerError("文字起こしが空のため要約できません。")

        user_prompt = USER_PROMPT_TEMPLATE.format(
            title=title,
            date=date,
            duration=duration,
            transcript=transcript,
            vocabulary=_vocabulary_block(vocabulary),
        )
        return self._generate(user_prompt)

    def _generate(self, user_prompt: str) -> SummaryResult:
        """バックエンドごとの生成処理。継承先で実装する。"""
        raise NotImplementedError

    def _warn_if_truncated(self, truncated: bool) -> None:
        """出力上限で打ち切られた場合に警告する。"""
        if truncated:
            logger.warning(
                "要約が出力上限に達したため途中で終了しました。"
                "`summarize --force` でやり直せます。"
            )


class ApiSummarizer(BaseSummarizer):
    """Claude API を直接呼ぶ要約クライアント。"""

    def __init__(
        self,
        api_key: str,
        model: str = "claude-opus-5",
        max_tokens: int = 8000,
        effort: str = "high",
    ) -> None:
        super().__init__(model=model, max_tokens=max_tokens, effort=effort)
        if not api_key:
            raise SummarizerError("ANTHROPIC_API_KEY が設定されていません。")

        import anthropic

        self._anthropic = anthropic
        self._client = anthropic.Anthropic(api_key=api_key)

    def _generate(self, user_prompt: str) -> SummaryResult:
        message = self._create_message(user_prompt)
        stop_reason = getattr(message, "stop_reason", None)

        if stop_reason == "refusal":
            details = getattr(message, "stop_details", None)
            category = getattr(details, "category", None) if details else None
            raise SummarizerError(
                "モデルが応答を拒否しました"
                + (f"（分類: {category}）" if category else "")
                + "。文字起こしは保存済みです。"
            )

        text = "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        ).strip()
        if not text:
            raise SummarizerError("要約が空でした。")

        # 出力上限に達した場合、末尾の見出しが丸ごと欠けたまま返る。
        # そのまま保存すると欠落に気づけないため、結果に印を付けて呼び出し側へ伝える。
        truncated = stop_reason == "max_tokens"
        if truncated:
            logger.warning(
                "要約が出力上限（max_tokens=%d）に達したため途中で終了しました。"
                "config.toml の [summarizer] max_tokens を増やして "
                "`summarize --force` でやり直せます。",
                self.max_tokens,
            )

        usage = message.usage
        return SummaryResult(
            text=text,
            model=getattr(message, "model", self.model),
            input_tokens=getattr(usage, "input_tokens", 0) or 0,
            output_tokens=getattr(usage, "output_tokens", 0) or 0,
            truncated=truncated,
        )

    def _create_message(self, user_prompt: str):
        """要約リクエストを送る。

        長い文字起こしを扱うためストリーミングで送信する。
        Claude Opus 5 の安全分類器が拒否した場合に備え、サーバ側フォールバックを
        既定で有効にする。SDK やアカウントが未対応の場合は通常呼び出しに落とす。
        """
        common = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": user_prompt}],
            "output_config": {"effort": self.effort},
        }

        try:
            with self._client.beta.messages.stream(
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                **common,
            ) as stream:
                return stream.get_final_message()
        except (TypeError, self._anthropic.BadRequestError) as exc:
            logger.info(
                "サーバ側フォールバックを利用できないため、通常のリクエストで再試行します: %s",
                exc,
            )
        except self._anthropic.APIStatusError as exc:
            raise SummarizerError(f"Claude API がエラーを返しました: {exc}") from exc
        except self._anthropic.APIConnectionError as exc:
            raise SummarizerError(f"Claude API に接続できませんでした: {exc}") from exc

        try:
            with self._client.messages.stream(**common) as stream:
                return stream.get_final_message()
        except self._anthropic.APIStatusError as exc:
            raise SummarizerError(f"Claude API がエラーを返しました: {exc}") from exc
        except self._anthropic.APIConnectionError as exc:
            raise SummarizerError(f"Claude API に接続できませんでした: {exc}") from exc


# Claude Code に渡さない認証用の環境変数。
# これらが環境にあると claude.ai のログインより優先されるため、cli バックエンドでも
# API キーで実行され（従量課金が発生し）、キーが無効なら起動自体に失敗する。
# .env の ANTHROPIC_API_KEY は api バックエンドのために読み込んでいるので、
# ここで取り除く。
CLI_EXCLUDED_ENV_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")


def _cli_env() -> dict[str, str]:
    """Claude Code に渡す環境変数を組み立てる（認証用の変数を取り除く）。"""
    env = dict(os.environ)
    removed = [name for name in CLI_EXCLUDED_ENV_VARS if env.pop(name, None)]
    if removed:
        logger.debug(
            "Claude Code には %s を渡しません（claude.ai のログインを使うため）。",
            "、".join(removed),
        )
    return env


class CliSummarizer(BaseSummarizer):
    """Claude Code (`claude -p`) を呼ぶ要約クライアント。

    APIキーを持たず、認証と利用枠は Claude Code のものを使う。
    そのため API の従量課金は発生しないが、Claude Code の利用枠を消費する。

    注意: `claude -p` は Claude Code 自身のシステムプロンプトも毎回送るため、
    1回あたり数万トークンの固定的な上乗せがある。本数が多いと利用枠を
    早く使い切るので、大量に処理する場合は API バックエンドの方が向く。
    """

    def __init__(
        self,
        model: str = "claude-opus-5",
        max_tokens: int = 8000,
        effort: str = "high",
        timeout_sec: float = CLI_TIMEOUT_SEC,
    ) -> None:
        super().__init__(model=model, max_tokens=max_tokens, effort=effort)
        self.timeout_sec = timeout_sec

        executable = shutil.which("claude")
        if executable is None:
            raise SummarizerError(
                "Claude Code (claude) が見つかりません。\n"
                "    インストールするか、config.toml の [summarizer] backend を "
                '"api" に戻してください。'
            )
        self._executable = executable

    def _generate(self, user_prompt: str) -> SummaryResult:
        command = [
            self._executable,
            "--print",
            "--output-format", "json",
            "--model", self.model,
            # 要約にツールは不要。勝手にファイルを読み書きさせない。
            "--allowed-tools", "",
            "--append-system-prompt", SYSTEM_PROMPT,
        ]
        logger.debug("Claude Code を呼び出します: %s", " ".join(command[:7]))

        try:
            completed = subprocess.run(
                command,
                input=user_prompt.encode("utf-8"),
                capture_output=True,
                timeout=self.timeout_sec,
                env=_cli_env(),
            )
        except subprocess.TimeoutExpired as exc:
            raise SummarizerError(
                f"Claude Code が {self.timeout_sec:.0f} 秒以内に応答しませんでした。"
            ) from exc
        except OSError as exc:
            raise SummarizerError(f"Claude Code を実行できませんでした: {exc}") from exc

        if completed.returncode != 0:
            detail = completed.stderr.decode("utf-8", errors="replace").strip()[-400:]
            raise SummarizerError(
                f"Claude Code がエラーを返しました（終了コード {completed.returncode}）"
                + (f": {detail}" if detail else "")
            )

        return self._parse_output(completed.stdout.decode("utf-8", errors="replace"))

    def _parse_output(self, stdout: str) -> SummaryResult:
        """`--output-format json` の応答を SummaryResult に変換する。"""
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise SummarizerError(
                f"Claude Code の応答を解釈できませんでした: {stdout[:200]}"
            ) from exc

        if payload.get("is_error"):
            raise SummarizerError(
                "Claude Code が要約に失敗しました"
                + (f"（{payload.get('subtype')}）" if payload.get("subtype") else "")
            )

        text = str(payload.get("result") or "").strip()
        if not text:
            raise SummarizerError("要約が空でした。")

        truncated = payload.get("stop_reason") == "max_tokens"
        self._warn_if_truncated(truncated)

        usage = payload.get("usage") or {}
        # Claude Code は自身のシステムプロンプトをキャッシュとして送る。
        # input_tokens だけだとその分が抜け落ち、実際より極端に小さく見えるため、
        # キャッシュ分も足して「送った量」として扱う。
        input_tokens = sum(
            int(usage.get(key) or 0)
            for key in (
                "input_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
            )
        )
        cost = payload.get("total_cost_usd")
        return SummaryResult(
            text=text,
            model=self.model,
            input_tokens=input_tokens,
            output_tokens=int(usage.get("output_tokens") or 0),
            truncated=truncated,
            reported_cost_usd=float(cost) if cost is not None else None,
        )


def create_summarizer(config) -> BaseSummarizer:
    """設定に応じた要約クライアントを組み立てる。

    config は SummarizerConfig。backend の値でバックエンドを選ぶ。
    """
    common = {
        "model": config.model,
        "max_tokens": config.max_tokens,
        "effort": config.effort,
    }
    if config.backend == BACKEND_CLI:
        return CliSummarizer(**common)
    if config.backend != BACKEND_API:
        raise SummarizerError(
            f"[summarizer] backend の値が不正です: {config.backend!r}"
            f"（{BACKEND_API!r} か {BACKEND_CLI!r} を指定してください）"
        )
    return ApiSummarizer(api_key=config.api_key, **common)


def write_summary_file(
    result: SummaryResult, path: Path, title: str, date: str
) -> None:
    """要約結果を Markdown ファイルとして保存する。"""
    # CLI バックエンドでは API の課金は発生しない。請求されたと誤解されないよう、
    # 「API 換算」と明示して、Claude Code の利用量の目安として示す。
    if result.reported_cost_usd is not None:
        cost_text = f"API換算 ${result.estimated_cost_usd:.3f} / Claude Code の利用枠を消費"
    else:
        cost_text = f"概算 ${result.estimated_cost_usd:.3f}"
    lines = [
        f"# 要約: {title}",
        "",
        f"- 配信日時: {date}",
        f"- 生成モデル: `{result.model}`",
        f"- 消費トークン: 入力 {result.input_tokens:,} / 出力 {result.output_tokens:,}"
        f"（{cost_text}）",
    ]
    if result.truncated:
        lines.append(
            "- ⚠ **出力上限に達したため、この要約は途中で終わっています。**"
            "`config.toml` の `[summarizer] max_tokens` を増やし、"
            "`summarize --force` でやり直してください。"
        )
    lines += ["", "---", "", result.text, ""]
    path.write_text("\n".join(lines), encoding="utf-8")
