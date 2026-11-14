# 設定リファレンス

秘密情報の実際の値は書かない。雛形は `.env.example` を参照する。`config.toml` を変えたら、ツールを再起動する。

## 環境変数

`.env` に書く。

| 名前 | 説明 | 型 | デフォルト値 | 必須 |
|---|---|---|---|---|
| `ANTHROPIC_API_KEY` | 要約に使う Claude API のキー | 文字列 | なし | 要約を使う場合は、はい（未設定なら要約だけが実行できない） |

## 設定ファイル

`config.toml` に書く。

| 名前 | 説明 | 型 | デフォルト値 | 必須 |
|---|---|---|---|---|
| `channel.url` | 監視するチャンネルの URL（末尾のスラッシュは任意） | 文字列 | （リポジトリの値は特定のチャンネル） | はい |
| `channel.site_id` | チャンネルの内部 ID。空なら URL から自動で解決する | 文字列 | `""` | いいえ |
| `detector.poll_interval_idle_sec` | 通常時の確認間隔（秒） | 整数 | `300` | いいえ |
| `detector.poll_interval_near_sec` | 配信予定が近いときの確認間隔（秒） | 整数 | `30` | いいえ |
| `detector.near_window_min` | 予定の何分前後から密に確認するか | 整数 | `30` | いいえ |
| `detector.poll_interval_live_sec` | 録画中に配信の終了を確認する間隔（秒） | 整数 | `30` | いいえ |
| `detector.finish_confirm_count` | 配信の終了を確定するまでの連続確認回数 | 整数 | `3` | いいえ |
| `recorder.device_name` | 録音するループバックデバイスの名前の一部。空なら既定の再生デバイス | 文字列 | `""` | いいえ |
| `recorder.max_hours` | 1配信あたりの最大録音時間（時間） | 数値 | `8` | いいえ |
| `recorder.audio_format` | 保存する音声の形式（`opus` / `wav`） | 文字列 | `opus` | いいえ |
| `recorder.opus_bitrate_kbps` | opus のビットレート（kbps） | 整数 | `64` | いいえ |
| `video.enabled` | 配信画面も録画するか（`false` で音声のみ） | 真偽値 | `true` | いいえ |
| `video.display_index` | 録画するディスプレイの番号（`displays` で確認） | 整数 | `0` | いいえ |
| `video.height` | 出力の高さ（px）。幅は縦横比を保って決まる | 整数 | `1080` | いいえ |
| `video.framerate` | フレームレート（15 に下げると容量が約半分） | 整数 | `30` | いいえ |
| `video.quality_cq` | 画質。小さいほど高画質・大容量（26 / 30 / 34 が目安） | 整数 | `30` | いいえ |
| `video.crop` | 切り出す範囲（`"幅:高さ:X座標:Y座標"`）。空ならモニタ全体 | 文字列 | `""` | いいえ |
| `video.encoder` | エンコーダ。`auto` は NVENC を試し、失敗したら libx264 | 文字列 | `auto` | いいえ |
| `browser.enabled` | 専用ブラウザで自動再生・自動復旧するか | 真偽値 | `true` | いいえ |
| `browser.profile_dir` | ログイン情報（Cookie など）を保存するフォルダ | 文字列 | `.browser-profile` | いいえ |
| `browser.channel` | 使うブラウザ（`chrome` はインストール済みの Chrome、`chromium` は Playwright 同梱） | 文字列 | `chrome` | いいえ |
| `browser.fullscreen` | 再生が始まったらプレイヤーを全画面にするか | 真偽値 | `true` | いいえ |
| `browser.hide_comments` | コメント（重なり表示とコメント欄）を非表示にするか | 真偽値 | `true` | いいえ |
| `power.prevent_sleep` | 監視・録画の実行中にスリープを抑止するか | 真偽値 | `true` | いいえ |
| `transcriber.model` | faster-whisper のモデル（VRAM 不足なら `medium` や `large-v3-turbo`） | 文字列 | `large-v3` | いいえ |
| `transcriber.device` | `cuda` / `cpu`（cuda で失敗したら自動で cpu） | 文字列 | `cuda` | いいえ |
| `transcriber.compute_type` | `float16` / `int8_float16` / `int8` | 文字列 | `float16` | いいえ |
| `transcriber.language` | 認識言語（`""` で自動判定） | 文字列 | `ja` | いいえ |
| `transcriber.beam_size` | ビームサーチの幅 | 整数 | `5` | いいえ |
| `transcriber.vad_filter` | 無音区間を除去してから認識するか | 真偽値 | `true` | いいえ |
| `summarizer.enabled` | `false` で要約をスキップし、文字起こしのみ保存する | 真偽値 | `true` | いいえ |
| `summarizer.model` | 要約に使うモデル | 文字列 | `claude-opus-5` | いいえ |
| `summarizer.max_tokens` | 要約の最大出力トークン数 | 整数 | `8000` | いいえ |
| `summarizer.effort` | 思考の深さ（`low` / `medium` / `high` / `xhigh` / `max`） | 文字列 | `high` | いいえ |
| `archive.root` | アーカイブの保存先（このファイルからの相対パス、または絶対パス） | 文字列 | `archive` | いいえ |
| `retention.audio_days` | 音声の保持日数（`0` で永久保持） | 整数 | `30` | いいえ |
| `retention.video_days` | 映像の保持日数（`0` で永久保持） | 整数 | `7` | いいえ |

「デフォルト値」は、リポジトリの `config.toml` の値。項目を省いた場合にコード（`config.py`）が使う既定値も同じ。ただし `browser.enabled` だけは、コードの既定値が `false`（`config.toml` では `true`）。

## コマンドラインオプション

`.\run.ps1 [-v] [-c CONFIG] <コマンド> [オプション]`

| コマンド | オプション | 説明 | 型 | デフォルト値 | 必須 |
|---|---|---|---|---|---|
| （共通） | `-v`, `--verbose` | 詳細ログを出力する | フラグ | オフ | いいえ |
| （共通） | `-c`, `--config` | 設定ファイルのパス | パス | `config.toml` | いいえ |
| `gui` / `watch` / `status` / `devices` / `displays` / `browser-login` / `index` | （なし） | — | — | — | — |
| `browser-check` | `--index` | `archives` の番号 | 整数 | `1` | いいえ |
| `browser-check` | `--url` | 確認する URL を直接指定する | 文字列 | なし | いいえ |
| `browser-check` | `-w`, `--wait` | 読み込みを待つ秒数 | 整数 | `15` | いいえ |
| `archives` | `-n`, `--number` | 表示件数 | 整数 | すべて | いいえ |
| `capture` | `--index` | `archives` の番号（配信・動画とも） | 整数 | なし | いいえ |
| `capture` | `-t`, `--title` | タイトル（未指定なら API から取得） | 文字列 | なし | いいえ |
| `capture` | `-m`, `--minutes` | 録音する分数（API の尺より優先） | 数値 | なし | いいえ |
| `capture` | `--no-video` | 画面録画をせず音声のみ | フラグ | オフ | いいえ |
| `record` | `-m`, `--minutes` | 録画する分数（未指定なら Ctrl+C まで） | 数値 | なし | いいえ |
| `record` | `-o`, `--output` | 出力ファイル名 | 文字列 | `record_日時.mp4` | いいえ |
| `record` | `--no-audio` | 音声を録らず映像だけ記録する | フラグ | オフ | いいえ |
| `transcribe` / `summarize` | `paths` | アーカイブのフォルダ、または音声・動画ファイル（複数可） | 文字列（位置引数） | なし | はい |
| `transcribe` / `summarize` | `-f`, `--force` | 実行済みでもやり直す | フラグ | オフ | いいえ |
| `transcribe` / `summarize` | `-o`, `--output` | 出力先フォルダ（ファイル指定時のみ有効） | パス | 入力ファイルと同じ場所 | いいえ |
| `transcribe` / `summarize` | `-t`, `--title` | タイトル | 文字列 | ファイル名 / 配信タイトル | いいえ |
| `cleanup` | `-n`, `--dry-run` | 削除せず対象だけ表示する | フラグ | オフ | いいえ |
