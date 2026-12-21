# 0008. 要約の実行方法に Claude Code を選べるようにする

- ステータス: Accepted
- 日付: 2026-12-22

## 背景（Context）

要約は Claude API を直接呼んでいた。利用には Anthropic の API キーが必要で、使った分だけ従量課金される。一方、開発には Claude Code を使っており、こちらは定額のプランで利用枠を持っている。API の課金を増やさずに、手持ちの Claude Code の枠で要約したい。

## 決定内容（Decision）

- `[summarizer] backend` を追加し、`"api"`（従来どおり Claude API を呼ぶ）と `"cli"`（`claude -p` で Claude Code を呼ぶ）を選べるようにする。
- `summarizer.py` を、共通部分の `BaseSummarizer` と、`ApiSummarizer` / `CliSummarizer` の2実装に分ける。生成の呼び分けは `create_summarizer()` が行う。
- プロンプト（`SYSTEM_PROMPT` / `USER_PROMPT_TEMPLATE`）と出力の構成は、両方で共通にする。
- `cli` では、`--allowed-tools ""` を付けてツールを使わせない。要約にツールは不要で、ファイルを読み書きさせないため。

## 理由と検討した代替案（Consequences / Alternatives）

- API キーがなくても要約できる。API の従量課金は発生しない。
- ただし `claude -p` は Claude Code 自身のシステムプロンプトも毎回送るため、**1回あたり約 5 万トークンの固定的な上乗せ**がある（実測）。本数が多いと Claude Code の利用枠を早く使い切るので、大量に処理するなら `api` の方が向く。
- `cli` では `max_tokens` と `effort` を渡せないため、この2つは無視される。
- `cli` が返すコストは「API で同じ処理をした場合の換算額」であり、実際に請求される額ではない。請求されたと誤解されないよう、`summary.md` とログでは「API換算」と明示する。
- Claude Code のプランの想定に合う使い方かは、利用者が判断する。
- 検討した代替案: API 専用のまま、キーの設定を促す。要約だけのために課金を始めたくない場合に応えられないため、採らない。
