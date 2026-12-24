# nicochannel-live-summarizer

コミットの書式、バージョン、タグ、CHANGELOG の規約（全プロジェクト共通）は、ここには書かない。このファイルは、このリポジトリ固有の事実だけを書く。

## 概要
ニコニコチャンネルプラスで、自分が有料会員登録しているチャンネルの配信を、自動で録音・録画してアーカイブし、あとから文字起こし・要約する個人用ツール。

## 技術スタックと主要ディレクトリ
- Python 3.11 以上 / Windows。PyAudioWPatch（WASAPI ループバック録音）、ffmpeg（画面録画・音声変換）、faster-whisper（文字起こし）、Playwright（専用ブラウザ）、anthropic（要約の `api` バックエンド）、Claude Code の `claude -p`（要約の `cli` バックエンド。既定）、tkinter（GUI）。
- `src/nicochannel_live_summarizer/`: 本体（`__main__.py` CLI、`pipeline.py` 処理の流れ、`detector.py` 配信の検知、`recorder.py` 録音、`screen_recorder.py` 録画、`browser.py` 専用ブラウザ、`transcriber.py` 文字起こし、`summarizer.py` 要約、`archive.py` アーカイブ、`gui.py` GUI など）
- `run.ps1`（コマンドの入口）、`gui.bat`・`gui_launcher.py`（GUI の起動）、`create-shortcut.ps1`（デスクトップのショートカット）
- `config.toml`: 設定（雛形は `config.example.toml`）。`vocabulary.txt`: 登録した単語（雛形は `vocabulary.example.txt`）。`.env`: API キー（雛形は `.env.example`）
- 詳細は [docs/architecture.md](docs/architecture.md)

## コマンド
```powershell
.\run.ps1 --help       # コマンドの一覧
.\run.ps1 status       # 配信状況の確認（公開 API を読むだけ）
.\run.ps1 devices      # 録音デバイスの一覧
.\run.ps1 displays     # ディスプレイの一覧
```
- ビルド: なし。テスト: なし（自動テストはない）。lint: なし。
- 動作の確認には、会員登録済みのアカウントで配信を再生できるブラウザ、録音デバイス、API キーが必要。自動対応の専用クローンでは実行できないので、完了報告に「確認できていない点」として書く。
- ※ 自動対応でコマンドを実行するには、dev-hub の `tools\claude-auto\config.ps1` の `$ExtraTools` で許可が必要。

## コーディング規約
- コメント・docstring・メッセージは日本語。モジュールの先頭の docstring に、そのモジュールの役割を書く。
- 型ヒントを付け、`from __future__ import annotations` を使う。
- `CHANGELOG.md` は、小見出しを使わず、`-` の箇条書きで書いている。v1.19.2 以前の見出しには日付がない（Git 管理を始める前の履歴で、日付の記録がないため）。v1.19.3 以降は日付を付ける。

## バージョンの記録場所
リリースのときに、次をすべて同じコミットで更新する。
- `src/nicochannel_live_summarizer/__init__.py` の `__version__`
- `README.md` の冒頭の「バージョン」の行
- `CHANGELOG.md` の見出し（`## [X.Y.Z] - YYYY-MM-DD`）

GitHub Releases は作らない（配布物がないため、タグだけでリリースとする）。

## ドキュメント更新ルール
今後の開発で、次の変更を行う際は、同じ作業の中で該当ドキュメントも更新すること。
- 機能の追加・変更・削除 → `docs/spec.md`、`docs/usage.md`、`CHANGELOG.md`
- 構成や設計の変更 → `docs/architecture.md`
- 設定項目の追加・変更 → `docs/configuration.md`
- 技術選定や設計方針を変える判断 → 新しい ADR を `docs/adr/` に追加する（既存の ADR は書き換えず、ステータスを Superseded にして、新しい ADR から参照する）
- バージョンを上げるとき → `CHANGELOG.md` に新しいバージョンの節（`## [X.Y.Z] - YYYY-MM-DD`）を追加し、「バージョンの記録場所」のファイルをすべて同じコミットで更新する

## 注意事項
- **非公開のリポジトリ。**
- `/.env`（API キー）、`/.browser-profile/`（専用ブラウザのログインセッション、Cookie）、録音・録画したデータ（`archive/`）、`/config.toml`（購読チャンネル・録音デバイス。雛形は `config.example.toml`）、`/vocabulary.txt`（登録した単語。雛形は `vocabulary.example.txt`）は Git 管理外。コミット、issue のコメント、ログに出さない。
- 録音・録画は、実際に再生されている音声・画面をキャプチャする方式だけにする。配信の暗号化ストリームを直接取得・保存する実装は入れない（[docs/spec.md](docs/spec.md#利用の前提)）。
