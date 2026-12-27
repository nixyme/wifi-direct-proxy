# Wi-Fi Direct Proxy · Per-app VPN split tunneling over Wi-Fi

[简体中文](README.md) · **English** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

[Website](https://nixyme.github.io/wifi-direct-proxy/en/) · [Download](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [Report an issue](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

If transcription or downloads keep timing out, route that app’s HTTP and HTTPS traffic through your wireless adapter. Other apps keep their network settings.

## Install with Codex

Paste this prompt into Codex on the computer that will run the proxy.

```text
Install Wi-Fi Direct Proxy from the latest release at https://github.com/nixyme/wifi-direct-proxy. Read the README and installer, check Wi-Fi, Python 3.9+ and curl, then install for my user and verify with status and check. Keep my VPN connected and leave system and app settings alone. Report the proxy URL, selected adapter and how to stop and restart it. Explain any failure.
```

## Manual installation

Connect to Wi-Fi, download and extract the latest ZIP, and open a terminal in that directory. Use Python 3.9+ and curl as a regular user.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang en
```

Task Scheduler starts the proxy at login. If detection fails, run `Get-NetAdapter -Physical` in PowerShell and append `--interface 12` to `install`, replacing 12 with your adapter’s ifIndex.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang en
```

Linux uses a systemd user service. Without systemd, run `python3 wifi.py run` in the foreground. macOS uses a LaunchAgent. To choose an interface, append `--interface wlp2s0` or `--interface en0` to `install`, using your adapter’s name.

## Configure one app

Select HTTP even for HTTPS sites. Enter `http://127.0.0.1:18763` and leave credentials blank. If the port is busy, add `--port 18764` to `install` and use that port in the app.

## Check the connection

Make a request in the app, then run `status` with the same Python command. Check the log for the interface used. Compare success rates and median times with the command below, replacing the URL and port as needed.

```sh
python3 wifi.py status --lang en
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang en
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## Manage the service

Use `stop`, `start` or `restart` in place of `status`. Reinstall to update and keep the configuration. Restore the app’s original proxy settings before running `uninstall`.

The proxy listens only on loopback and forwards TCP via HTTP and HTTPS CONNECT. It uses AliDNS for DNS over HTTPS by default. UDP and SOCKS are unsupported. VPN kill switches or mandatory tunnels can block direct connections.
