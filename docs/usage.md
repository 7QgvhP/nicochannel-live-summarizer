# 使用方法

## 前提条件

- Windows 10 / 11
- Python 3.11 以上
- ffmpeg（音声の圧縮・画面録画に使う。なくても音声を WAV のまま保存する形で動く）
- NVIDIA GPU（推奨。ないと自動で CPU で動くが、文字起こしが数倍〜十数倍遅くなる）
- 要約を使う場合は、次のどちらか
  - Claude Code（既定。`[summarizer] backend = "cli"`。ログイン済みの `claude` コマンド）
  - Anthropic の API キー（`[summarizer] backend = "api"` にする場合）

## インストール

すでに `.venv` フォルダがあれば構築済みなので不要。以下は1行ずつ、上から順に実行する。

1. ffmpeg（未導入の場合のみ）。導入直後は、新しいターミナルを開き直す（PATH の反映のため）。
   ```powershell
   winget install --id Gyan.FFmpeg -e
   ```
2. 仮想環境を作る。
   ```powershell
   python -m venv .venv
   ```
3. 依存パッケージを入れる（数分かかる。CUDA 関連で 1.3GB ほどダウンロードする）。
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
4. 専用ブラウザ（配信ページの自動再生）に使う Chromium を入れる。
   ```powershell
   .\.venv\Scripts\python.exe -m playwright install chromium
   ```
5. 要約を使う場合。既定では Claude Code を使うので、ログイン済みであれば設定は要らない。
   Claude API を使うなら、`config.toml` の `[summarizer] backend` を `"api"` にして、`.env` を作って API キーを記入する（キーは https://console.anthropic.com/settings/keys で取得）。
   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```
6. 設定ファイルを雛形から作り、`[channel] url` に監視するチャンネルの URL を書く。
   `config.toml` は Git 管理外なので、clone した直後には存在しない。
   ```powershell
   Copy-Item config.example.toml config.toml
   notepad config.toml
   ```
7. 単語を登録する場合は、雛形から作る（任意。あとからでよい）。
   ```powershell
   Copy-Item vocabulary.example.txt vocabulary.txt
   ```

やり直す場合は、`.venv` を削除してから 2 を実行する。`.venv` を消しても、アーカイブ（`archive`）と設定（`config.toml`、`vocabulary.txt`、`.env`）は残る。

## 基本的な使い方

PowerShell から `run.ps1` 経由で実行する（仮想環境の有効化は不要）。

```powershell
.\run.ps1 <コマンド>
```

「このシステムではスクリプトの実行が無効になっているため…」と出る場合は、一度だけ次を実行して許可する（自分のユーザー領域にのみ適用される）。

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### GUI で操作する
`gui.bat` をダブルクリックする（`.\run.ps1 gui` でも開ける）。デスクトップにアイコンを置く場合は、一度だけ `.\create-shortcut.ps1` を実行する。

- 左に各コマンドのボタン、右に実行ログ、下に保存済みの録画の一覧が並ぶ。
- 一番外側の枠（「録画」「文字起こし・要約」「確認」「整理」「ログ」「保存済みの録画」）は太線で囲み、見出しを太字にしている。枠の中にある内側の枠は細線のまま。
- 「アーカイブ番号」「録画する分数」などの設定は、それを使うボタンと同じ枠の中にある。
- 「今の画面をそのまま録画」の「録画する分数」は、既定で空（無制限）。空のままなら、停止ボタンを押すまで録画し続ける。
- 「チャンネルをブラウザで開く」で、設定したチャンネルのトップページを既定のブラウザで開く。
- 「専用ブラウザにログイン（初回のみ）」と「再生できるか確認」は、確認が終わったら「停止」を押すとブラウザが閉じる
  （コマンドで実行した場合は Enter を押す）。
- 一覧から録画を選んで、文字起こし・要約・フォルダを開く、ができる。
- 実行中は停止ボタンで中断できる（Ctrl+C と同じ扱いで、録画中でもここまでの内容を保存する）。
- `gui.bat` とショートカットは `pythonw.exe` で起動するため、コンソールの窓は出ない。

以降の説明はコマンドで書くが、すべて GUI のボタンからも実行できる。

### まず動作を確認する

```powershell
.\run.ps1 status                    # 現在の配信状況と配信予定
.\run.ps1 devices                   # 録音に使えるデバイス
.\run.ps1 displays                  # 画面録画に使えるディスプレイ
.\run.ps1 capture --index 1 --minutes 1   # 過去の配信を1分だけ取り込む
```

- 結果に「⚠ 録音の 100% が無音でした」と出る場合は、録音デバイスの選択が誤っている。`devices` で表示された名前の一部を `config.toml` の `[recorder] device_name` に設定する。
- 録画を使う場合は、本番の前に必ずこの方法で確認する。生成された動画を再生し、配信の映像部分が黒くなっていないかを見る。黒くなる場合は、`[video] enabled = false` にして音声のみに戻す。

## ユースケース別の手順

### 新しい配信を監視して録る
```powershell
.\run.ps1 watch
```
配信が始まると、自動で録音・録画を始める。配信をブラウザで開いて再生したままにする。止めるには Ctrl+C。

スリープ中は配信を検知できない。配信予定の時刻までに PC を起動し、`watch` を実行しておく。抑止が効いているかは、起動時のログ「スリープを抑止します」で確認できる（管理者権限があれば `powercfg /requests` でも確認できる）。

### 過去の配信・動画を取り込む
```powershell
.\run.ps1 archives                    # 過去の配信と動画の一覧（新しい順。-n で件数を絞る）
.\run.ps1 capture --index 1           # 番号を指定して取り込む
.\run.ps1 capture --index 3 5 7      # 複数をまとめて（1本ずつ順に取り込む）
.\run.ps1 capture --index 10-14      # 範囲で指定（10〜14 の5本）
.\run.ps1 capture --title "配信タイトル" --minutes 90   # 90分間録音（タイトルは自分で指定）
.\run.ps1 capture --title "配信タイトル"               # Ctrl+C を押すまで録音
```

手順:
1. `capture` を実行する。
2. 専用ブラウザが配信ページを開いて自動で再生する（`[browser] enabled = true` のとき）。
   以前その配信を途中まで見ていると、サイトがその位置から再生しようとするが、自動で先頭に戻す。
   自動で再生できなかった場合は、開いているウィンドウで手動で再生する。**その場合は、自分で先頭に戻してから放置する。**
3. 放置する。再生時間が経過すると自動で止まり、保存される。複数指定したときは、次の配信へ自動で進む。
   途中でやめたいときは Ctrl+C（GUI なら「停止」）を押す。そのときの1本はここまでが保存され、**残りの取り込みは行われない**。
4. あとから `transcribe` / `summarize` を実行する（実行するコマンドは終了時に表示される）。

同じ配信をもう一度取り込むと、前回の録音は上書きされず、`_2` を付けた別のフォルダに保存される。

### 今の画面を録画する
```powershell
.\run.ps1 record -m 10                      # 10分間録画（archive\record_日時.mp4）
.\run.ps1 record                            # Ctrl+C を押すまで録画
.\run.ps1 record -m 30 -o "C:\output\memo.mp4"   # 出力先を指定
.\run.ps1 record -m 30 --no-audio           # 映像だけ記録
```
画質・ディスプレイの設定は `config.toml` の `[video]` を使う。不要になったファイルは手動で削除する。

### 文字起こし・要約する
```powershell
# まず文字起こしだけ実行して内容を確認する（課金なし）
.\run.ps1 transcribe "archive\2026-08-17_配信タイトル"
# 内容に問題がなければ要約する（課金あり）
.\run.ps1 summarize  "archive\2026-08-17_配信タイトル"
# 手持ちのファイルに対して
.\run.ps1 transcribe "C:\path\to\動画.mp4"
# 複数まとめて（フォルダとファイルを混ぜてもよい）
.\run.ps1 transcribe "a.mp3" "b.mp4" "archive\..."
# モデルを変えて要約だけやり直す（文字起こしは再実行されない）
.\run.ps1 summarize "archive\..." --force
# 出力先・タイトルの指定（ファイル指定時）
.\run.ps1 transcribe "動画.mp4" -o "C:\output" -t "打ち合わせの記録"
```
複数指定した場合、モデルの読み込みは最初の1回だけで、2件目以降はその分速くなる。

### よく出てくる単語を登録して、誤変換を減らす
配信者名や番組の固有名詞など、音声認識が取り違えやすい語を `vocabulary.txt` に登録しておくと、
文字起こしと要約の両方で使われる。設定ファイル（`config.toml`）とは別のファイルで、
プロジェクトのルートに置く。

```
# 行頭が # の行はコメント、空行は読み飛ばす
雲乃上ゆめみ
びっぐらぶ # 空白のあとの # から行末までは注釈として無視する
```

- 文字起こしでは認識のヒントになり、誤認識そのものが減る。ただしヒントなので、必ずその表記になるとは限らない。
- 要約では「正しい表記の一覧」として渡され、文字起こしで直らなかった分を直せる。
- 登録できるのは文字起こしに渡す分で 30 語まで。超えると警告が出て、残りは使われない。
- 実際に誤変換される語だけを入れる。多すぎると 1 語あたりの効き目が薄れる。
- 登録を変えたあと、すでにある文字起こしに反映するには `transcribe ... --force` でやり直す。

### 一覧の再生成と、古い音声・映像の削除
```powershell
.\run.ps1 index              # INDEX.md を作り直す
.\run.ps1 cleanup --dry-run  # 削除の対象を確認する
.\run.ps1 cleanup            # 削除する
```
残しておきたい配信がある場合は、期限が来る前に `transcribe` を実行するか、`[retention]` の日数を延ばす（`0` で永久保持）。

## 容量と費用の目安

画面録画の容量:

| 設定 | 1時間あたり | 2時間配信×月20本 |
|---|---|---|
| 1080p30（既定） | 約 1〜1.8 GB | 約 40〜70 GB |
| 720p30 | 約 0.5〜0.7 GB | 約 20〜28 GB |
| 音声のみ | 約 30 MB | 約 1.2 GB |

費用がかかるのは要約だけ（文字起こし・録画はローカル実行で無料）。

既定の `[summarizer] backend = "cli"` では、Claude Code の利用枠を使うので、API の課金は発生しない。ただし `claude -p` は Claude Code 自身のシステムプロンプトも毎回送るため、1回あたり約5万トークンの上乗せがある。本数が多いと利用枠を早く使い切る。

`backend = "api"` にした場合は、使った分だけ課金される。1時間の雑談配信でおよそ2万トークン、`claude-opus-5` で1配信あたり約26円（月20配信で約520円）が目安。安く抑えたい場合は、`[summarizer] model` を `claude-sonnet-5` や `claude-haiku-4-5` に変える。単価は `src/nicochannel_live_summarizer/summarizer.py` の `MODEL_PRICES`。

## よくあるエラーと対処

| 症状 | 原因と対処 |
|---|---|
| セットアップで `The token '&&' is not a valid statement separator` | Windows PowerShell 5.1 は `&&` に対応していない。コマンドを1行ずつ実行する |
| `.\run.ps1` がメモ帳などで開いてしまう | PowerShell 以外から実行している。PowerShell を開いて実行する |
| 「このシステムではスクリプトの実行が無効になっているため…」 | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` を一度実行する |
| `invalid choice: 'device'` | コマンド名の綴りの誤り（正しくは `devices`）。エラーに出るコマンドの一覧を確認する |
| `run.ps1` が「仮想環境が見つかりません」で止まる | `.venv` がない。インストールの 2 と 3 を実行する |
| `python` が見つからない | Python 3.11 以上を、インストーラーで「Add python.exe to PATH」にチェックを入れて入れる。新しいターミナルを開き直す |
| 「録音の 100% が無音でした」 | 録音デバイスの誤りか、配信を再生していない。`devices` で名前を確認し、`[recorder] device_name` に設定する |
| 長時間の録音で、途中から無音になっていた | スリープや省電力でブラウザの再生が止まった可能性が高い。PC を復帰させただけでは再生は戻らず、ページの再読み込みが必要な場合がある。ときどきログの無音の警告を確認する |
| 取り込んだ音声の冒頭が欠けている | 視聴履歴から途中の位置で再生された。自分で再生した場合は先頭に戻してから放置する。自動再生なら先頭に戻るが、戻せなかった場合はログに警告が出る |
| 固有名詞がいつも別の字になる | `vocabulary.txt` に正しい表記を登録する。すでにある文字起こしに反映するには `transcribe ... --force` でやり直す |
| 文字起こしが CPU で動いてしまう | GPU 用のライブラリ（`nvidia-cublas-cu12`、`nvidia-cudnn-cu12`）が入っているか確認する。`-v` を付けて実行すると、ログに理由が出る |
| VRAM が足りないというエラー | `[transcriber] model` を `medium`、`compute_type` を `int8_float16` に下げる |
| `ffmpeg: 見つかりません` | 導入直後は新しいターミナルを開き直す。見つからない場合も、音声は WAV のまま保存される |
| 要約だけ失敗した | 文字起こしは保存済み。`summarize` で要約だけ再実行する |
| `Claude Code (claude) が見つかりません` | `backend = "cli"` だが `claude` が PATH にない。Claude Code を入れるか、`backend` を `"api"` に戻す |
| 要約が途中で終わっている | 出力の上限に達した。`[summarizer] max_tokens`（既定 8000）を増やし、`summarize ... --force` でやり直す |
| 要約の内容が気に入らない、別のモデルで試したい | `[summarizer] model` を変え、`summarize ... --force` を実行する（文字起こしはやり直されない） |
| 「すでに別のプロセスが実行中です」 | `watch` か `capture` がすでに動いている。表示された PID を `Stop-Process -Id <PID> -Force` で終了してから起動し直す |
| 「このアーカイブはまだ視聴できません」 | 配信終了後の変換処理が終わっていない。`archives` で「未公開」が「1時間47分」のような表示に変われば取り込める |
| PC がスリープして録り逃した | `[power] prevent_sleep` が `false` になっていないか確認する。`watch` を実行していない間は抑止しない |
| 録画の配信部分が黒い | 保護された再生経路が使われている。回避策は取らず、`[video] enabled = false` にして音声のみに戻す |
| 録画に別のモニタが写っている | `displays` で番号を確認し、`[video] display_index` を変える（縦置きのモニタは回転前の解像度で表示されることがある） |
| 映像と音声がずれている | 差が30秒を超える場合は補正しない（ログに警告が出る）。録画の開始・停止のタイミングを確認する |
| ディスクの空きが足りない | `cleanup --dry-run` で対象を確認し、`[retention] video_days` を短くしてから `cleanup` を実行する。`[video] height` を下げるのも有効 |
| 取り込みが無音になった | `capture` の実行後にブラウザで再生を始めていない。再生していない間は無音が記録される |
| 取り込みが途中で切れた | `--minutes` で時間を指定する（既定は API が返す尺 ＋ 120 秒）。`[recorder] max_hours`（既定 8 時間）を超えると強制停止する |
| 画面録画が途中で止まった（警告が出た） | 画面のロック、UAC のダイアログ、解像度の変更などで画面を取得できなくなった。ここまでの映像は保存される |
