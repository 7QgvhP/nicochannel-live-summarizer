# 0005. 文字起こしは faster-whisper でローカルに実行する

- ステータス: Accepted（推定：コードから逆算）
- 日付: 不明

## 背景（Context）

数時間の配信の音声を、日本語で文字起こしする必要がある。

## 決定内容（Decision）

faster-whisper の `large-v3` を、ローカル（GPU、なければ CPU）で実行する。

## 理由と検討した代替案（Consequences / Alternatives）

- 音声が外部に送られない（`transcriber.py` の docstring より）。課金がない。
- GPU（CUDA 12）用のライブラリで、依存のダウンロードが 1.3GB ほどになる。GPU がないと数倍〜十数倍遅い。
- `large-v3` を選んだ理由：日本語で最も高精度（`config.toml` のコメントより）。
- 検討した代替案: 文字起こしの API。採用しなかった理由は TODO(要確認)。
