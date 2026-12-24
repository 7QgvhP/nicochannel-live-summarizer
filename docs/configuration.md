# 設定リファレンス

秘密情報の実際の値は書かない。雛形は `.env.example` を参照する。`config.toml` を変えたら、ツールを再起動する。

`config.toml` と `vocabulary.txt` は、購読チャンネルや録音デバイス、配信者名など環境ごとの内容を含むため **Git 管理外**。clone した直後には存在しないので、雛形（`config.example.toml`、`vocabulary.example.txt`）をコピーして作る。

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
| `power.prevent_sleep` | 監視・録画の実行中にスリープを抑止するか | 真偽値 | `true` | いいえ |
| `transcriber.model` | faster-whisper のモデル（VRAM 不足なら `medium` や `large-v3-turbo`） | 文字列 | `large-v3` | いいえ |
| `transcriber.device` | `cuda` / `cpu`（cuda で失敗したら自動で cpu） | 文字列 | `cuda` | いいえ |
| `transcriber.compute_type` | `float16` / `int8_float16` / `int8` | 文字列 | `float16` | いいえ |
| `transcriber.language` | 認識言語（`""` で自動判定） | 文字列 | `ja` | いいえ |
| `transcriber.beam_size` | ビームサーチの幅 | 整数 | `5` | いいえ |
| `transcriber.vad_filter` | 無音区間を除去してから認識するか | 真偽値 | `true` | いいえ |
| `browser.enabled` | `true` で専用ブラウザを使い、配信ページを自動で開いて再生する | 真偽値 | `true` | いいえ |
| `browser.profile_dir` | ログイン情報（Cookie 等）の保存先 | 文字列 | `.browser-profile` | いいえ |
| `browser.channel` | 使うブラウザ。`chromium` は Playwright 同梱版、`chrome` は実機の Chrome（Chrome では全画面化が失敗する。[ADR 0010](adr/0010-use-bundled-chromium.md)） | 文字列 | `chromium` | いいえ |
| `browser.fullscreen` | 再生開始時にプレイヤーを全画面にする | 真偽値 | `true` | いいえ |
| `browser.hide_comments` | コメントを非表示にする | 真偽値 | `true` | いいえ |
| `summarizer.enabled` | `false` で要約をスキップし、文字起こしのみ保存する | 真偽値 | `true` | いいえ |
| `summarizer.backend` | 要約の実行方法。`api`（Claude API を呼ぶ。APIキーが必要）か `cli`（Claude Code を呼ぶ。APIキー不要） | 文字列 | `cli` | いいえ |
| `summarizer.model` | 要約に使うモデル | 文字列 | `claude-opus-5` | いいえ |
| `summarizer.max_tokens` | 要約の最大出力トークン数 | 整数 | `8000` | いいえ |
| `summarizer.effort` | 思考の深さ（`low` / `medium` / `high` / `xhigh` / `max`） | 文字列 | `high` | いいえ |
| `archive.root` | アーカイブの保存先（このファイルからの相対パス、または絶対パス） | 文字列 | `archive` | いいえ |
| `retention.audio_days` | 音声の保持日数（`0` で永久保持） | 整数 | `30` | いいえ |
| `retention.video_days` | 映像の保持日数（`0` で永久保持） | 整数 | `7` | いいえ |

「デフォルト値」は、リポジトリの `config.toml` の値。項目を省いた場合にコード（`config.py`）が使う既定値も同じ。ただし `summarizer.backend` だけは、`config.toml` が `cli`、コードの既定値が `api`。

## 単語の登録（`vocabulary.txt`）

登録する単語は `config.toml` ではなく、同じフォルダの `vocabulary.txt` に書く。
よく書き換えるものなので、ほかの設定と混ぜず、1行1語で追記できるようにしている。

```
# 行頭が # の行はコメント、空行は読み飛ばす
雲乃上ゆめみ
びっぐらぶ # 空白のあとの # から行末までは注釈として無視する
C#         # 空白を挟まない # は語の一部として残る
```

- 文字コードは UTF-8。BOM 付きで保存されていても読める。
- ファイルがなくても動く（単語を登録していないのと同じ扱い）。
- 同じ語を重ねて書いても、重複は除かれる（登録順は保つ）。
- 置き場所はファイル名で固定しており、設定では変えられない（`config.py` の `VOCABULARY_FILENAME`）。

### 使われ方

登録した単語は、次の 2 か所で使われる。どちらも同じ一覧を使う。

| | 文字起こし | 要約 |
|---|---|---|
| 渡し方 | faster-whisper の `hotwords` | プロンプトの「正しい表記の一覧」 |
| 効果 | 誤認識そのものを減らす | 誤変換を後から直す |
| 確実性 | ヒントなので、必ずそう書かれるとは限らない | 文脈から判断できれば直る |

注意点:

- 文字起こしに渡せるのは **30 語まで**（`transcriber.py` の `MAX_HOTWORDS`）。超えた分は使われず、警告が出る。faster-whisper が長すぎる `hotwords` を黙って切り捨てるため、手前で絞っている。
- 語を増やすほど 1 語あたりの効き目は薄れる。実際に誤変換される語だけを登録する。
- 音がまったく違う語は直らない。文字起こしで直らなかった分は、要約側で拾う。
- 空にしておけば、登録なしの従来どおりに動く。

### `summarizer.backend` の選び方

| | `api` | `cli` |
|---|---|---|
| 認証 | `.env` の `ANTHROPIC_API_KEY` | Claude Code のログイン |
| 費用 | API の従量課金 | Claude Code の利用枠を消費（API の課金なし） |
| 1回あたりの上乗せ | なし | **約5万トークン**（Claude Code 自身のシステムプロンプト） |
| `max_tokens` / `effort` | 効く | **無視される**（CLI に渡せないため） |
| 向いている場面 | 本数が多いとき | 手持ちの Claude Code の枠で済ませたいとき |

`cli` では、`claude` を呼ぶときに `ANTHROPIC_API_KEY` と `ANTHROPIC_AUTH_TOKEN` を環境変数から取り除いて渡す。これらが残っていると Claude Code は claude.ai のログインより API キーを優先し、`cli` を選んでいるのに従量課金が発生する。キーが無効な場合は起動自体に失敗する（`.env` の `ANTHROPIC_API_KEY` は `api` のために読み込んでいるため、ここで取り除いている）。

`cli` を使うには、`claude` コマンドが PATH 上にあり、ログイン済みである必要がある。`summary.md` に出る金額は、`cli` の場合「API で同じ処理をしたらいくらか」の換算額であり、実際に請求される額ではない。

## コマンドラインオプション

`.\run.ps1 [-v] [-c CONFIG] <コマンド> [オプション]`

| コマンド | オプション | 説明 | 型 | デフォルト値 | 必須 |
|---|---|---|---|---|---|
| （共通） | `-v`, `--verbose` | 詳細ログを出力する | フラグ | オフ | いいえ |
| （共通） | `-c`, `--config` | 設定ファイルのパス | パス | `config.toml` | いいえ |
| `gui` / `watch` / `status` / `devices` / `displays` / `index` | （なし） | — | — | — | — |
| `archives` | `-n`, `--number` | 表示件数 | 整数 | すべて | いいえ |
| `capture` | `--index` | `archives` の番号（配信・動画とも）。複数可、範囲も可（例: `3` / `3 5 7` / `10-14`） | 整数の並び | なし | いいえ |
| `capture` | `-t`, `--title` | タイトル（未指定なら API から取得） | 文字列 | なし | いいえ |
| `capture` | `-m`, `--minutes` | 録音する分数（API の尺より優先） | 数値 | なし | いいえ |
| `capture` | `--gap` | 連続取り込みで、次の1本を始めるまでの待ち時間（秒） | 数値 | `30` | いいえ |
| `record` | `-m`, `--minutes` | 録画する分数（未指定なら Ctrl+C まで） | 数値 | なし | いいえ |
| `record` | `-o`, `--output` | 出力ファイル名 | 文字列 | `record_日時.mp4` | いいえ |
| `record` | `--no-audio` | 音声を録らず映像だけ記録する | フラグ | オフ | いいえ |
| `transcribe` / `summarize` | `paths` | アーカイブのフォルダ、または音声・動画ファイル（複数可） | 文字列（位置引数） | なし | はい |
| `transcribe` / `summarize` | `-f`, `--force` | 実行済みでもやり直す | フラグ | オフ | いいえ |
| `transcribe` / `summarize` | `-o`, `--output` | 出力先フォルダ（ファイル指定時のみ有効） | パス | 入力ファイルと同じ場所 | いいえ |
| `transcribe` / `summarize` | `-t`, `--title` | タイトル | 文字列 | ファイル名 / 配信タイトル | いいえ |
| `cleanup` | `-n`, `--dry-run` | 削除せず対象だけ表示する | フラグ | オフ | いいえ |
