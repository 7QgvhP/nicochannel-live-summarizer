"""設定ファイル（config.toml・vocabulary.txt）と環境変数（.env）の読み込み。"""

from __future__ import annotations

import logging
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

# プロジェクトのルートディレクトリ（src/<パッケージ>/config.py から2階層上）
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config.toml"
DEFAULT_ENV_PATH = PROJECT_ROOT / ".env"

# 登録する単語の一覧を置くファイル名（config.toml と同じフォルダに置く）
VOCABULARY_FILENAME = "vocabulary.txt"
DEFAULT_VOCABULARY_PATH = PROJECT_ROOT / VOCABULARY_FILENAME

logger = logging.getLogger(__name__)

# vocabulary.txt の行末注釈（空白のあとに続く # 以降）を落とすための正規表現
_VOCABULARY_COMMENT = re.compile(r"\s#")


@dataclass
class ChannelConfig:
    """監視対象チャンネルの設定。"""

    url: str
    site_id: str = ""

    @property
    def normalized_url(self) -> str:
        """APIに渡す形式（末尾スラッシュなし）のURLを返す。"""
        return self.url.rstrip("/")


@dataclass
class DetectorConfig:
    """配信検知の設定。"""

    poll_interval_idle_sec: int = 300
    poll_interval_near_sec: int = 30
    near_window_min: int = 30
    poll_interval_live_sec: int = 30
    finish_confirm_count: int = 3


@dataclass
class RecorderConfig:
    """録音の設定。"""

    device_name: str = ""
    max_hours: float = 8.0
    audio_format: str = "opus"
    opus_bitrate_kbps: int = 64


@dataclass
class VideoConfig:
    """画面録画の設定。"""

    enabled: bool = True
    display_index: int = 0
    height: int = 1080
    framerate: int = 30
    quality_cq: int = 30
    crop: str = ""
    encoder: str = "auto"


@dataclass
class BrowserConfig:
    """配信ページを再生し続ける専用ブラウザの設定。"""

    enabled: bool = False
    profile_dir: str = ".browser-profile"
    channel: str = "chromium"
    fullscreen: bool = True
    hide_comments: bool = True

    def resolve_profile_dir(self, base: Path) -> Path:
        """プロファイルの保存先を絶対パスで返す。"""
        path = Path(self.profile_dir)
        return path if path.is_absolute() else (base / path).resolve()


@dataclass
class PowerConfig:
    """スリープ抑止の設定。"""

    prevent_sleep: bool = True


@dataclass
class TranscriberConfig:
    """文字起こしの設定。"""

    model: str = "large-v3"
    device: str = "cuda"
    compute_type: str = "float16"
    language: str = "ja"
    beam_size: int = 5
    vad_filter: bool = True


@dataclass
class SummarizerConfig:
    """要約の設定。"""

    enabled: bool = True
    # "api"（Claude API を直接呼ぶ）か "cli"（Claude Code を呼ぶ）
    backend: str = "api"
    model: str = "claude-opus-5"
    max_tokens: int = 8000
    effort: str = "high"
    api_key: str = ""

    @property
    def available(self) -> bool:
        """要約を実行できる状態かを返す。

        cli バックエンドは Claude Code 側が認証を持つため、APIキーを要求しない。
        """
        if not self.enabled:
            return False
        if self.backend == "cli":
            return True
        return bool(self.api_key)


@dataclass
class VocabularyConfig:
    """あらかじめ登録しておく単語（固有名詞・専門用語）の設定。

    文字起こしでは認識のヒント（hotwords）として、要約では正しい表記の
    一覧として、同じリストを使う。

    単語は config.toml ではなく vocabulary.txt に書く。よく書き換えるものなので、
    ほかの設定と混ぜず、1行1語で追記できるようにしている。
    """

    words: list[str] = field(default_factory=list)
    path: Path | None = None

    def cleaned(self) -> list[str]:
        """空文字と重複を除いた単語の一覧を返す（登録順は保つ）。"""
        seen: set[str] = set()
        result: list[str] = []
        for word in self.words:
            text = str(word).strip()
            if text and text not in seen:
                seen.add(text)
                result.append(text)
        return result


@dataclass
class ArchiveConfig:
    """アーカイブ保存先の設定。"""

    root: Path = field(default_factory=lambda: PROJECT_ROOT / "archive")


@dataclass
class RetentionConfig:
    """保持期間の設定。"""

    audio_days: int = 30
    video_days: int = 7


@dataclass
class Config:
    """アプリケーション全体の設定。"""

    channel: ChannelConfig
    detector: DetectorConfig
    recorder: RecorderConfig
    video: VideoConfig
    browser: BrowserConfig
    power: PowerConfig
    transcriber: TranscriberConfig
    summarizer: SummarizerConfig
    vocabulary: VocabularyConfig
    archive: ArchiveConfig
    retention: RetentionConfig


def _load_env_file(env_path: Path) -> None:
    """.env ファイルを読み込み、未設定の環境変数だけを補う。

    既に環境変数が設定されている場合はそちらを優先する（上書きしない）。
    """
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def load_vocabulary(path: Path) -> list[str]:
    """登録された単語の一覧をファイルから読み込む。

    1行に1語。行頭が # の行はコメント、空行は読み飛ばす。
    空白のあとに続く # から行末までも、注釈として読み飛ばす。
    語の途中の # は残すので、`C#` のような語もそのまま書ける。
    ファイルがなければ空の一覧を返す（単語を登録していないのと同じ扱い）。
    """
    if not path.is_file():
        return []

    words: list[str] = []
    # BOM 付きで保存された場合に1語目が壊れないよう utf-8-sig で読む
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        # 「空白 + #」以降を注釈として落とす（`C#` を壊さないため、
        # 空白を挟まない # は語の一部として残す）
        text = _VOCABULARY_COMMENT.split(line, maxsplit=1)[0].strip()
        if not text or text.startswith("#"):
            continue
        words.append(text)
    return words


def load_config(config_path: Path | None = None) -> Config:
    """config.toml・vocabulary.txt・.env を読み込み、Config を組み立てて返す。"""
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.is_file():
        raise FileNotFoundError(
            f"設定ファイルが見つかりません: {path}\n"
            "config.toml をプロジェクトルートに配置してください。"
        )

    _load_env_file(DEFAULT_ENV_PATH)

    with path.open("rb") as f:
        raw = tomllib.load(f)

    channel_raw = raw.get("channel", {})
    if not channel_raw.get("url"):
        raise ValueError("config.toml の [channel] url が設定されていません。")

    archive_raw = raw.get("archive", {})
    archive_root = Path(archive_raw.get("root", "archive"))
    if not archive_root.is_absolute():
        archive_root = (path.parent / archive_root).resolve()

    summarizer_raw = raw.get("summarizer", {})

    vocabulary_path = path.parent / VOCABULARY_FILENAME
    if raw.get("vocabulary"):
        # v1.26.0 で vocabulary.txt に移した。古い config.toml が残っていても
        # 黙って無視すると登録したつもりの単語が効かないため、警告する。
        logger.warning(
            "config.toml の [vocabulary] は使われなくなりました。"
            "単語は %s に1行1語で書いてください。",
            vocabulary_path,
        )

    return Config(
        channel=ChannelConfig(
            url=channel_raw["url"],
            site_id=str(channel_raw.get("site_id", "") or ""),
        ),
        detector=DetectorConfig(**raw.get("detector", {})),
        recorder=RecorderConfig(**raw.get("recorder", {})),
        video=VideoConfig(**raw.get("video", {})),
        browser=BrowserConfig(**raw.get("browser", {})),
        power=PowerConfig(**raw.get("power", {})),
        transcriber=TranscriberConfig(**raw.get("transcriber", {})),
        summarizer=SummarizerConfig(
            enabled=summarizer_raw.get("enabled", True),
            backend=summarizer_raw.get("backend", "api"),
            model=summarizer_raw.get("model", "claude-opus-5"),
            max_tokens=summarizer_raw.get("max_tokens", 8000),
            effort=summarizer_raw.get("effort", "high"),
            # APIキーはコードにも設定ファイルにも書かず、環境変数からのみ取得する。
            api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
        ),
        vocabulary=VocabularyConfig(
            words=load_vocabulary(vocabulary_path), path=vocabulary_path
        ),
        archive=ArchiveConfig(root=archive_root),
        retention=RetentionConfig(**raw.get("retention", {})),
    )
