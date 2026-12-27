# Wi-Fi Direct Proxy · VPN 分流，讓指定應用程式透過 Wi-Fi 直連

[简体中文](README.md) · [English](README.en.md) · **繁體中文** · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

[官網](https://nixyme.github.io/wifi-direct-proxy/zh-TW/) · [下載](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [回報問題](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

語音轉文字或下載經常逾時？讓該應用程式的 HTTP 和 HTTPS 連線透過無線網路介面傳送，其他應用程式沿用原本的網路設定。

## 使用 Codex 安裝

在要執行代理伺服器的電腦上開啟 Codex，貼上以下提示詞。

```text
請從 https://github.com/nixyme/wifi-direct-proxy 取得最新正式版。先閱讀說明和安裝程式，檢查 Wi-Fi、Python 3.9+ 和 curl，再為目前使用者安裝 Wi-Fi Direct Proxy，使用 status 和 check 驗證。保持 VPN 連線，保留系統和其他應用程式的設定。告訴我代理網址、網路介面以及停止和重新啟動的方法。若失敗請說明原因。
```

## 手動安裝

連上 Wi-Fi，下載並解壓縮最新的 ZIP 檔，在該資料夾開啟終端機。請以一般使用者身分執行，需有 Python 3.9+ 和 curl。

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang zh-TW
```

工作排程器會在登入時啟動代理伺服器。若無法自動偵測，請在 PowerShell 執行 `Get-NetAdapter -Physical`，在 `install` 後加上 `--interface 12`，將 12 換成無線網卡的 ifIndex。

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang zh-TW
```

Linux 使用 systemd 使用者服務。若沒有 systemd，請在前景執行 `python3 wifi.py run`。macOS 使用 LaunchAgent。若要指定網路介面，在 `install` 後加上 `--interface wlp2s0` 或 `--interface en0`，並換成實際介面名稱。

## 設定單一應用程式

即使瀏覽 HTTPS 網站也請選擇 HTTP。輸入 `http://127.0.0.1:18763`，帳號和密碼留空。若連接埠已被佔用，在 `install` 後加上 `--port 18764`，並在應用程式填入新連接埠。

## 驗證連線

在應用程式發出請求，再用相同的 Python 指令執行 `status`。查看記錄檔中的網路介面。使用下方指令比較成功率和耗時中位數，依需求替換網址和連接埠。

```sh
python3 wifi.py status --lang zh-TW
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang zh-TW
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## 管理服務

將 `status` 換成 `stop`、`start` 或 `restart`。重新安裝即可更新並保留設定。執行 `uninstall` 前，請先還原應用程式的代理設定。

代理伺服器僅監聽本機回送位址，透過 HTTP 和 HTTPS CONNECT 轉送 TCP 連線。預設使用 AliDNS 的 DNS over HTTPS。功能範圍限於 TCP，UDP 和 SOCKS 無法使用。VPN 的斷線保護或強制通道可能阻擋直連。
