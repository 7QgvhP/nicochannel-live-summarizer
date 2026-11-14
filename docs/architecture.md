# 設計

## 全体構成

```mermaid
flowchart LR
    CLI[run.ps1 / gui.bat] --> M[__main__.py]
    M --> P[pipeline.py<br/>検知→録音→保存]
    P --> D[detector.py<br/>公開 API のポーリング]
    P --> REC[recorder.py<br/>WASAPI ループバック]
    P --> SR[screen_recorder.py<br/>ffmpeg ddagrab]
    P --> B[browser.py<br/>専用ブラウザ]
    P --> PW[power.py<br/>スリープの抑止]
    P --> L[lock.py<br/>多重起動の防止]
    P --> A[archive.py<br/>フォルダと INDEX.md]
    M --> T[target.py<br/>処理対象]
    T --> TR[transcriber.py<br/>faster-whisper]
    T --> SU[summarizer.py<br/>Claude API]
    D --> API[(ニコニコチャンネルプラス<br/>公開 API)]
    SU --> CL[(Claude API)]
```

## ディレクトリ構成と各モジュールの責務

| パス | 責務 |
|---|---|
| `__main__.py` | コマンドラインインターフェース（各コマンドの入口） |
| `pipeline.py` | 検知 → 録音 → 文字起こし → 要約 → アーカイブの流れ |
| `detector.py` | チャンネルの配信・動画の情報を、公開 API から取得する（ページは JS で描画されるため API を使う） |
| `recorder.py` | Windows の WASAPI ループバックで、システム音声を録音する |
| `screen_recorder.py` | ffmpeg の ddagrab（Desktop Duplication）で、画面を録画する |
| `ffmpeg_tools.py` | ffmpeg の探索、音声の変換、映像と音声の結合 |
| `browser.py` | 配信ページを再生し続けるための専用ブラウザ（Playwright） |
| `power.py` | 実行中のスリープの抑止 |
| `lock.py` | 録音を伴うコマンドの多重起動の防止 |
| `target.py` | 文字起こし・要約の処理対象（アーカイブのフォルダ、または手持ちのファイル）を同じように扱う |
| `transcriber.py` | faster-whisper による、タイムスタンプ付きの文字起こし（すべてローカル） |
| `summarizer.py` | 文字起こしを Claude API で要約する。モデルごとの単価（`MODEL_PRICES`）を持つ |
| `archive.py` | 配信ごとのフォルダの管理と、`INDEX.md` の生成 |
| `config.py` | `config.toml` と `.env` の読み込み |
| `gui.py` | ボタン操作の画面（tkinter）。各コマンドを別プロセス（`python -m nicochannel_live_summarizer`）で実行する |
| `run.ps1` | 仮想環境の Python で、`src` をインポートパスに通して実行する（出力は UTF-8） |
| `gui.bat`、`gui_launcher.py`、`create-shortcut.ps1` | GUI の起動（`pythonw.exe`）と、デスクトップのショートカットの作成 |

（`__main__.py` などは `src/nicochannel_live_summarizer/` の下にある）

## データの流れ

`watch` の流れ。

```mermaid
sequenceDiagram
    participant P as pipeline.py
    participant D as detector.py
    participant R as recorder.py / screen_recorder.py
    participant B as browser.py
    participant A as archive.py
    P->>P: 多重起動のロック、スリープの抑止
    loop 監視
        P->>D: 配信状況を確認（通常 300 秒、予定の前後は 30 秒ごと）
    end
    D-->>P: 配信開始
    P->>R: 録音・録画を開始（別プロセス）
    P->>B: 専用ブラウザで再生、全画面、コメント非表示
    loop 録画中
        P->>D: 終了の確認（30 秒ごと、3回続けて確定）
        P->>B: 3分以上無音なら再生状態を確認し、復旧
    end
    P->>R: 停止
    R-->>P: 映像と音声を結合し、開始時刻のずれを補正
    P->>A: フォルダに保存し、INDEX.md を更新
```

文字起こし・要約は、この流れでは実行しない（[ADR 0003](adr/0003-separate-capture-and-processing.md)）。

## 外部依存

| 依存 | 用途 |
|---|---|
| requests | 配信の検知（公開 API のポーリング） |
| tzdata | タイムゾーンの情報（Windows には IANA のタイムゾーン情報がないため） |
| PyAudioWPatch | WASAPI ループバック録音（仮想オーディオデバイスの導入が不要） |
| ffmpeg | 画面録画（ddagrab、NVENC / libx264）、音声の変換、結合 |
| faster-whisper、nvidia-cublas-cu12、nvidia-cudnn-cu12 | 文字起こし（ローカル・GPU。[ADR 0005](adr/0005-local-transcription.md)） |
| anthropic | 要約（Claude API） |
| Playwright | 専用ブラウザの制御（再生の監視・自動復旧） |
| tkinter（標準） | GUI |
