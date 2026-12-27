# Wi-Fi Direct Proxy · VPN のアプリ別分割トンネリングと Wi-Fi 直接接続

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · **日本語** · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

[公式サイト](https://nixyme.github.io/wifi-direct-proxy/ja/) · [ダウンロード](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [問題を報告](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

文字起こしやダウンロードがタイムアウトするときは、そのアプリの HTTP・HTTPS 通信を無線 LAN アダプターに割り当ててみましょう。他のアプリの設定はそのままです。

## Codex でインストール

プロキシを使うパソコンで Codex を開き、次の文を貼り付けてください。

```text
https://github.com/nixyme/wifi-direct-proxy から最新版を取得し、README とインストーラーを確認してください。Wi-Fi、Python 3.9 以上、curl を確認して、現在のユーザー用に Wi-Fi Direct Proxy をインストールし、status と check で動作を検証してください。VPN は接続したまま、システムとアプリの設定は変更しないでください。プロキシの URL、使用するアダプター、停止と再起動の方法を教えてください。失敗した場合は原因を説明してください。
```

## 手動でインストール

Wi-Fi に接続し、最新版の ZIP ファイルをダウンロードして展開します。そのフォルダーでターミナルを開き、一般ユーザーとして実行します。Python 3.9 以上と curl が必要です。

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang ja
```

タスク スケジューラがログイン時に起動します。自動検出できない場合は PowerShell で `Get-NetAdapter -Physical` を実行します。`install` の後に `--interface 12` を追加し、12 を実際の ifIndex に置き換えます。

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang ja
```

Linux は systemd のユーザーサービスを使います。systemd がない場合は `python3 wifi.py run` をフォアグラウンドで実行します。macOS は LaunchAgent を使います。手動で指定する場合は `install` の後に `--interface wlp2s0` または `--interface en0` を追加し、実際のインターフェース名を使います。

## アプリのプロキシ設定

HTTPS サイトでも HTTP を選択します。`http://127.0.0.1:18763` を入力し、ユーザー名とパスワードは空欄にします。ポートが使用中なら `install` に `--port 18764` を追加し、アプリでも同じポートを指定します。

## 接続を確認

アプリで通信した後、同じ Python コマンドで `status` を実行し、ログで使用したインターフェースを確認します。次のコマンドで成功率と所要時間の中央値を比較できます。URL とポートは必要に応じて変更してください。

```sh
python3 wifi.py status --lang ja
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang ja
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## サービスの管理

`status` の代わりに `stop`、`start`、`restart` を指定できます。再インストールすると設定を引き継いで更新できます。`uninstall` の前にアプリのプロキシ設定を元に戻してください。

プロキシはループバックでのみ待ち受け、HTTP と HTTPS CONNECT で TCP 通信を転送します。既定の DNS over HTTPS は AliDNS です。UDP と SOCKS は対象外です。VPN のキルスイッチや強制トンネルにより直接接続できない場合があります。
