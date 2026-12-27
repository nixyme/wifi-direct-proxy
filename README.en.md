# Wi-Fi Direct Proxy — per-app VPN split tunneling on Windows, Linux and macOS

[中文说明](README.md) · [Project website](https://nixyme.github.io/wifi-direct-proxy/en/) · [Download](https://github.com/nixyme/wifi-direct-proxy/releases/latest)

Keep your VPN connected while a voice transcription tool, download manager or other app uses your Wi-Fi connection. Set the app's HTTP proxy to `http://127.0.0.1:18763`. Wi-Fi Direct Proxy binds the outgoing TCP connections to a network interface and leaves other apps' settings alone.

## Install and verify

Connect to Wi-Fi and use Python 3.9+ and curl. Download the latest release, extract it and open a terminal in the project directory.

**Windows 10/11** uses Task Scheduler and PowerShell's NetAdapter module.

```powershell
py -3 wifi.py install
py -3 wifi.py check
```

**Linux and macOS** use a systemd user service and a LaunchAgent respectively.

```sh
python3 wifi.py install
python3 wifi.py check
```

On Linux without systemd, use `python3 wifi.py run` in the foreground. To specify an interface, add `--interface` and its name, or the Windows adapter's numeric ifIndex, to the install command. Use `--port 18764` if the default port is busy.

## Configure one app

Choose **HTTP** even for HTTPS sites. Use host `127.0.0.1`, the port printed by the installer and no credentials. Make a request in the app and inspect the log path from `wifi.py status`. Switch back to the original setting if the app needs a route provided by the VPN.

## Compare routes

Run `python3 benchmark.py https://example.com/ --rounds 10` with your target URL and optional `--port`. Compare success rates and median request times. A different route can improve a particular connection and slow down another.

## Manage the service

Run `wifi.py status`, `stop`, `start`, `restart` or `uninstall` with the same Python command. Restore your app's proxy settings before uninstalling. Reinstalling from the new release preserves the existing configuration.

The proxy listens on loopback only. It supports HTTP and HTTPS CONNECT, with DNS over HTTPS via AliDNS by default. It does not handle UDP, SOCKS or system-wide traffic. VPN kill switches and enforced tunnels may prevent a direct route. Use it where your network policy allows.

[Source and issue tracker](https://github.com/nixyme/wifi-direct-proxy) · [MIT license](LICENSE)
