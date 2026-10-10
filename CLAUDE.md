# nicochannel-live-summarizer

共通ルール（コミットの書式、バージョン、タグ、CHANGELOG）は、ここには書きません。このファイルは、このリポジトリ固有の事実だけを書きます。

## 概要
ニコニコチャンネルプラスで、自分が有料会員登録しているチャンネルの配信を、自動で録音・録画してアーカイブし、あとから文字起こし・要約する個人用ツールです。

## 構成と技術
- Python 3.11 以上 / Windows。ffmpeg を使います（任意）。文字起こしはローカル実行、要約は API を使います（課金あり）。
- `src/nicochannel_live_summarizer/`: 本体
  - 配信の検知（`detector.py`）、専用ブラウザ（`browser.py`）、録音・録画（`recorder.py`、`screen_recorder.py`）
  - 文字起こし（`transcriber.py`）、要約（`summarizer.py`）、アーカイブ（`archive.py`）、GUI（`gui.py`）
- `run.ps1`、`gui.bat`、`gui_launcher.py`、`create-shortcut.ps1`: 起動用
- `config.toml`: 設定。`.env`: API キー（雛形は `.env.example`）

## ビルド・テストの手順
自動テストはありません。動作の確認は、README の「まず動作確認」のコマンドを、手元の環境で実行して行います。
- 確認には、会員登録済みのアカウントでログインした専用ブラウザ、録音デバイス、API キーが必要です。自動対応の専用クローンでは実行できないので、完了報告に「確認できていない点」として書いてください。

## バージョンの記録場所
リリースのときに、次をすべて同じコミットで更新します。
- `src/nicochannel_live_summarizer/__init__.py` の `__version__`
- `README.md` の末尾の「現在のバージョン: **vX.Y.Z**」
- `CHANGELOG.md` の見出し（`## [X.Y.Z] - YYYY-MM-DD`）

## 注意事項
- **非公開のリポジトリです。**
- `/.env`（API キー）、`/.browser-profile/`（ログインセッション、Cookie）、録音・録画したデータは、Git 管理外です。コミット、issue のコメント、ログに出さないでください。
- `CHANGELOG.md` の v1.19.2 以前の見出しには、日付がありません（Git 管理を始める前の履歴で、日付の記録がないため）。v1.19.3 以降は、日付を付けます。
- `CHANGELOG.md` は、小見出しを使わず、`-` の箇条書きで書いています。
