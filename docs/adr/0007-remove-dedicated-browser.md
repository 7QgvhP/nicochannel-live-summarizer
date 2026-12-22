# 0007. 専用ブラウザでの再生・復旧をやめる

- ステータス: Superseded（[0009](0009-restore-dedicated-browser-for-batch-capture.md)）
- 日付: 2026-12-18

## 背景（Context）

[ADR 0006](0006-dedicated-browser-for-playback.md) で、Playwright の専用ブラウザで配信ページを開いて再生し、止まったら自動で復旧する機能を入れた。この機能の使用頻度は低く、ログインの手間や、Playwright への依存を保つ負担に見合わない。

## 決定内容（Decision）

- 専用ブラウザでの再生・復旧の機能（`browser.py`、`browser-login`、`browser-check`、`[browser]` の設定）を削除する。依存パッケージから Playwright を外す。
- 配信は、利用者が自分でブラウザを開いて再生する。録音中に3分以上音声が届かないときの警告は残す。
- 通常の録画（画面録画、`record`）は変えない。

## 理由と検討した代替案（Consequences / Alternatives）

- 依存とコードが減り、ログインセッション（`.browser-profile`）を管理する必要がなくなる。
- 不在時に再生が止まっても、自動では復旧しない。無音の警告で気づくしかない。
- 検討した代替案: 機能を残して既定を無効にする。使わないコードと依存を保つ負担が残るため、採らない。
