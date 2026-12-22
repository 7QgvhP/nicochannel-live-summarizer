# 設計判断記録（ADR）

重要な設計判断を、1判断1ファイルで記録する。

## ファイル命名規則

`NNNN-短い題名.md`（`NNNN` は4桁の連番。題名は英小文字とハイフン）

## ステータス

| ステータス | 意味 |
|---|---|
| Proposed | 提案中 |
| Accepted | 採用済み |
| Deprecated | 廃止（後継なし） |
| Superseded | 別の ADR で置き換えられた（置き換えた ADR へのリンクを書く） |

## 運用

- 既存の ADR は書き換えない。判断を変えるときは新しい ADR を追加し、古い ADR のステータスを Superseded にする。

## 一覧

| 番号 | 題名 | ステータス | 日付 |
|---|---|---|---|
| [0001](0001-record-architecture-decisions.md) | ADR で設計判断を記録する | Accepted | 2026-11-15 |
| [0002](0002-capture-playback-only.md) | 再生中の音声・画面のキャプチャだけで録る | Accepted | 2026-09-21 以前 |
| [0003](0003-separate-capture-and-processing.md) | 録ることと、文字起こし・要約を分ける | Accepted | 2026-09-21 以前 |
| [0004](0004-record-whole-monitor.md) | 画面録画はモニタ1枚を丸ごと録る | Accepted | 2026-09-21 以前 |
| [0005](0005-local-transcription.md) | 文字起こしは faster-whisper でローカルに実行する | Accepted | 2026-09-21 以前 |
| [0006](0006-dedicated-browser-for-playback.md) | 専用ブラウザで再生し、止まったら自動で復旧する | Superseded（0007） | 2026-09-21 以前 |
| [0007](0007-remove-dedicated-browser.md) | 専用ブラウザでの再生・復旧をやめる | Superseded（0009） | 2026-12-18 |
| [0008](0008-summarize-via-claude-code.md) | 要約の実行方法に Claude Code を選べるようにする | Accepted | 2026-12-22 |
| [0009](0009-restore-dedicated-browser-for-batch-capture.md) | 連続取り込みのために専用ブラウザを復活させる | Accepted | 2026-12-22 |
| [0010](0010-use-bundled-chromium.md) | 専用ブラウザに Playwright 同梱の Chromium を使う | Accepted | 2026-12-23 |

「2026-09-21 以前」は、Git での管理を始めた日（v1.19.2）より前に決めた判断。
