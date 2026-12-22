# 0010. 専用ブラウザに Playwright 同梱の Chromium を使う

- ステータス: Accepted
- 日付: 2026-12-23

## 背景（Context）

[ADR 0009](0009-restore-dedicated-browser-for-batch-capture.md) で専用ブラウザを復活させたあと、`watch` でプレイヤーの全画面化が必ず失敗するようになった。

調べたところ、原因はインストール済みの Chrome 159 だった。`Element.requestFullscreen()` が `TypeError: not granted` で拒否され、サイトの全画面ボタンを押しても何も起きない。次の点は実機で確認して除外した。

- 配信ページ固有の問題ではない（`example.com` でも同じく失敗する）
- クリックは正当なユーザー操作として扱われている（`isTrusted` / `userActivation.isActive` / `hasFocus` がいずれも真）
- 自動操作の検知（`navigator.webdriver`、`--enable-automation`）を外しても変わらない
- Chrome の企業ポリシーによる禁止はない（`document.fullscreenEnabled` は真）

ブラウザを入れ替えると結果が分かれた。

| ブラウザ | `requestFullscreen()` |
|---|---|
| インストール済み Chrome 159 | `TypeError: not granted`（失敗） |
| Playwright 同梱の Chromium 151 | 成功 |

Playwright 1.62.0 が想定する Chromium は 151 で、Chrome 159 とは 8 世代離れている。この組み合わせで、Chrome のブラウザプロセス側が全画面要求を拒否している。

## 決定内容（Decision）

- `[browser] channel` の既定値を `"chromium"` とし、Playwright 同梱の Chromium を使う。`channel` にこの値が入っているときは、Playwright に `channel` を渡さない。
- `"chrome"` を指定すればインストール済みの Chrome も引き続き使える（全画面化は失敗する）。
- 全画面にする場合は、ウィンドウ自体を `--start-fullscreen` で開く。最大化（`--start-maximized`）で開くと、プレイヤーを全画面にしてもウィンドウの高さ（画面より 135px ほど低い）までしか広がらない。
- あわせて、`launch_persistent_context` の `viewport=None` を `no_viewport=True` に直す。Python では「引数を渡さない」と `None` を渡すことを区別できず、既定の 1280x720 が適用されてしまうため。

## 理由と検討した代替案（Consequences / Alternatives）

- 全画面化が復旧し、プレイヤーが画面の 100%（1920x1080）を占めるようになった。擬似ビューポートがなくなったことで、拡大されない実解像度で録画できる。
- ログインセッション（`.browser-profile`）はそのまま引き継がれる。Chrome 159 が書いたプロファイルを Chromium 151 で開けること、Cookie とログイン状態が一致することを、コピーを使って確認した。再ログインは不要。
- セットアップに `playwright install chromium` が必要になる（従来は実機の Chrome を使うため不要だった）。起動に失敗したときは、エラーにこのコマンドを添える。
- Chromium は Chrome より更新が遅く、再生周りの不具合が将来起きる可能性はある。H.264 / AAC の再生と、実際の配信ページでの再生（`readyState = 4`）は確認済み。
- 検討した代替案1: Playwright を更新する（1.62.0 → 1.66.1）。新しい Chromium を同梱するため Chrome との組み合わせが解消する見込みはあるが、確実ではなく、依存の更新になるため採らなかった。将来 Chromium 側に問題が出たときの選択肢として残す。
- 検討した代替案2: 全画面化の失敗を許容する。映像にページのヘッダーが写り込み、下端が切れるため採らない。
- 検討した代替案3: シアターモードで代用する。画面占有が 71% にとどまるため採らない。
