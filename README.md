# NicoChannel Live Summarizer

ニコニコチャンネルプラスの配信を、自動で録音・録画してアーカイブし、あとから文字起こし・要約できる個人用ツール。

- バージョン: 1.27.0

## 概要

自分が有料会員登録しているチャンネルの配信の開始・終了を自動で検知し、再生中の音声と画面を録る。起動しておけば、寝ている間の配信も取り逃さない。過去のアーカイブ配信や動画も取り込める。
録るところまでと、文字起こし（ローカル実行・課金なし）・要約（Claude API・課金あり）は分かれていて、重い処理と課金を自分の判断で行える。

## 主な機能

- 配信の開始・終了の自動検知と、録音・録画（`watch`）
- 過去の配信・動画の取り込み（`capture`）と、今の画面の録画（`record`）
- 文字起こし（faster-whisper）と要約（Claude API）。手持ちの音声・動画ファイルにも使える
- 配信ごとのアーカイブと一覧（`INDEX.md`）、古い音声・映像の自動削除
- ボタン操作の画面（`gui.bat`）

## クイックスタート

前提：Windows 10 / 11、Python 3.11 以上、ffmpeg、（推奨）NVIDIA GPU。PowerShell で、1行ずつ実行する。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\run.ps1 status
```

監視するチャンネルは `config.toml` の `[channel] url` で設定する（`config.toml` は Git 管理外。`config.example.toml` をコピーして作る）。詳しくは [docs/usage.md](docs/usage.md) を参照。

## ドキュメント

| ファイル | 内容 |
|---|---|
| [docs/spec.md](docs/spec.md) | 仕様（何をするか。利用の前提、保存されるもの） |
| [docs/usage.md](docs/usage.md) | 使用方法（セットアップ、各コマンド、トラブル対処） |
| [docs/architecture.md](docs/architecture.md) | 設計（どう作っているか） |
| [docs/development.md](docs/development.md) | 開発者向けガイド |
| [docs/configuration.md](docs/configuration.md) | 設定リファレンス（`config.toml`、`.env`、コマンドラインオプション） |
| [docs/adr/](docs/adr/README.md) | 設計判断記録（ADR） |
| [CHANGELOG.md](CHANGELOG.md) | 変更履歴 |

## ライセンス

ライセンスは定めていない（非公開のリポジトリ）。
