# Wi-Fi Direct Proxy · VPN 常开，指定应用走 Wi-Fi 直连

**语音转写卡在连接中，网盘下载反复超时？** 给出问题的应用填一个本机 HTTP 代理地址，让它的请求走 Wi-Fi。VPN 保持连接，其他应用沿用原有网络规则。

**Windows 10/11 · Linux · macOS** ｜ [项目官网](https://nixyme.github.io/wifi-direct-proxy/) · [下载最新版](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [手动安装](#1-安装) · [代理设置](#2-只改需要直连的应用)

**简体中文** · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

## 用 Codex 自动安装并启动

在要使用代理的**电脑上打开 Codex**，选择本机工作目录，把下面整段复制到对话中发送。无需提前下载项目。安装完成后，把 Codex 返回的地址填进[应用的手动代理设置](#2-只改需要直连的应用)。

```text
请在这台电脑上帮我安装并启动 Wi-Fi Direct Proxy，设置为当前用户登录后自动运行。请直接执行和验证，遇到需要我授权的操作时再提示我。

1. 检查本机系统、Wi-Fi、curl 和 Python 3.9+。从 https://github.com/nixyme/wifi-direct-proxy 获取最新正式版，使用独立目录，避免覆盖已有文件。先读 README 和安装脚本。Windows 用 py -3，Linux 和 macOS 用 python3。
2. 保持 VPN 连接，不改系统或其他应用的代理设置，不提权。若本项目已安装，保留已有配置并启动服务。首次安装时运行 wifi.py install。若 18763 已被占用，保留原服务，选一个空闲端口并用 --port 指定。自动识别失败时用 --interface 指定实际 Wi-Fi 网卡，Windows 填 ifIndex，其他系统填网卡名。
3. 运行 wifi.py status 和 wifi.py check，核对服务状态、实际端口、Wi-Fi 网卡和网站响应。若失败，检查日志并尝试修复。仍无法启动时，告诉我具体原因和需要我做的操作。
4. 验证成功后，给我一个可以直接复制到应用里的完整 HTTP 代理地址，注明账号和密码留空，并告诉我如何暂停和恢复服务。
```

命令行会根据系统语言显示帮助和状态。也可手动指定，例如 `python3 wifi.py status --lang ja`。Windows 使用 `py -3` 替代 `python3`。可选语言代码为 `zh-CN`、`en`、`zh-TW`、`ja`、`fr`、`es`、`de`、`pt-BR`、`ko`、`ru`。

## VPN 分流怎么用？以闪电说为例

![指定应用通过本机 HTTP 代理走 Wi-Fi，其他应用沿用原有网络规则](docs/routes.png)

在应用中选择手动代理，填入 `http://127.0.0.1:18763`。代理把应用交给它的 TCP 连接绑定到 Wi-Fi 网卡。应用需要支持 HTTP 代理，强制全局隧道可能限制直连。

项目源自一次闪电说的故障排查。语音服务偶尔卡在 TLS 握手，录完一句话却等不到文字。把闪电说的手动代理指向本机后，火山语音、DeepSeek 和小米 MiMo 都完成了实际转写。这个案例使用的是项目的前身。[查看适用场景与实测数据](#wi-fi-直连会更快吗)

## 三步开始

### 1. 安装

按系统查看图文步骤和故障排查方法。[Windows 应用分流](https://nixyme.github.io/wifi-direct-proxy/windows/) · [Linux 绑定无线网卡](https://nixyme.github.io/wifi-direct-proxy/linux/) · [macOS 语音转写直连](https://nixyme.github.io/wifi-direct-proxy/macos/)

连接 Wi-Fi，准备 [Python 3.9+](https://www.python.org/downloads/) 和 curl。用普通用户运行，无需安装 Python 第三方包。

[下载 v1.2.0 ZIP](https://github.com/nixyme/wifi-direct-proxy/archive/refs/tags/v1.2.0.zip) 并解压。在解压后的项目目录打开终端。也可以用 Git 获取同一版本。

```sh
git clone --branch v1.2.0 https://github.com/nixyme/wifi-direct-proxy.git
cd wifi-direct-proxy
```

安装器会复制脚本到当前用户的目录并注册登录自启动。按系统选择一组命令。

**Windows 10/11** 在 PowerShell 运行，需启用任务计划程序和 NetAdapter 模块。若使用的是 `python` 命令，把下文的 `py -3` 换成 `python`。

```powershell
py -3 wifi.py install
py -3 wifi.py check
```

**Linux 与 macOS** 在终端运行。Linux 需要可用的 `systemctl --user`，建议使用 5.7 或更新的内核。

```sh
python3 wifi.py install
python3 wifi.py check
```

看到 `Listener: reachable` 和 `HTTP 200`，说明本机代理已启动，测试网站也能访问。若默认端口已被占用，在安装命令末尾加 `--port 18764`，后续在应用里填实际端口。下文的 `python3` 在 Windows 上换成 `py -3`。

### 2. 只改需要直连的应用

在应用的网络设置里找到**手动代理**。类型选 **HTTP**，地址填 `127.0.0.1`，端口填 `18763`。只有一个输入框时，直接复制 `http://127.0.0.1:18763`。

![HTTP 代理填写示意，地址为 127.0.0.1，端口为 18763，账号密码留空](docs/settings.png)

| 应用 | 在哪里填 | 适合什么情况 |
| --- | --- | --- |
| 闪电说 | 网络设置 → 手动代理 | 语音服务反复连接超时 |
| 百度网盘 | 设置 → 代理设置 → 使用 HTTP 代理 | 下载或同步频繁中断 |
| Audio Jam | 网络代理 → 手动代理，保存后重启 | 联网功能经常超时 |
| WorkBuddy、QwenWorkCN | 网络代理 → 手动配置 → 测试连接 | 主要使用国内服务，且当前连接不稳定 |

先记下原选项，方便恢复。**应用交给这个代理的全部请求都会走 Wi-Fi**。如果一个应用同时依赖海外服务，先确认那些服务能通过本地网络访问。请在允许自行选择出口的网络环境中使用。

### 3. 用应用本身验证

在应用里发起一次请求，例如用闪电说录一句话，确认文字正常出现。运行 `python3 wifi.py status`，打开输出中 `Log` 指向的文件，查看最近几条连接记录。

请求时出现 `connected CONNECT` 或 `connected HTTP`，说明代理已建立连接。核对 `interface` 是否是你的 Wi-Fi 网卡。日志中的 `setup_ms` 是 DNS 查询和 TCP 建连耗时，完整转写时间还取决于服务端。

## Wi-Fi 直连会更快吗？

![百度原路径 164.7 毫秒，Wi-Fi 代理 91.3 毫秒。example.com 原路径 296.9 毫秒，Wi-Fi 代理 1042.8 毫秒](docs/benchmark.png)

同一台 Mac 在 VPN 保持连接时，百度这一轮的中位耗时缩短了约 **45%**，而 example.com 明显变慢。两条路径在两组测试中均全部成功。**最有价值的用法是给经常超时的应用换路，再看它是否更稳定。**

测试于 2026-12-27 在 macOS 27.2.1 上完成。原路径使用 curl 的默认网络设置。每轮交替请求同一网址，采用 HTTP/1.1，每次建立新连接，统计成功请求的总耗时中位数。网络环境、DNS 和服务端节点都会影响结果。

在自己电脑上复测，换成应用常用的公开网址即可。若改过代理端口，请加上 `--port 18764`。

```sh
python3 benchmark.py https://www.baidu.com/ --rounds 16
python3 benchmark.py https://example.com/ --rounds 10
```

## 自启动与日常管理

安装后，代理随**当前用户登录**启动。安装目录独立于下载目录，保留 Python 解释器即可。

| 系统 | 自启动方式 | 安装目录 |
| --- | --- | --- |
| Windows | 任务计划程序，任务名以 `WiFiDirectProxy-` 开头 | `%LOCALAPPDATA%\WiFiDirectProxy` |
| Linux | 用户级 systemd，`wifi-direct-proxy.service` | `~/.local/share/WiFiDirectProxy`，设置了 `XDG_DATA_HOME` 时以它为准 |
| macOS | LaunchAgent，`io.github.wifidirect.proxy` | `~/Library/Application Support/WiFiDirectProxy` |

| 操作 | 在项目目录执行 |
| --- | --- |
| 查看端口、网卡和运行状态 | `python3 wifi.py status` |
| 检查指定网站 | `python3 wifi.py check https://www.baidu.com/` |
| 暂停到下次登录 | `python3 wifi.py stop` |
| 立即启动 | `python3 wifi.py start` |
| 修改配置后重启 | `python3 wifi.py restart` |
| 升级并保留配置 | 在新版本目录运行 `python3 wifi.py install` |
| 卸载 | 先恢复应用原有代理设置，再运行 `python3 wifi.py uninstall` |

卸载会移除本工具的登录服务、安装文件、配置和日志。删除下载目录后，仍可使用上表安装目录里的管理脚本。升级旧版本时，从新下载的目录运行安装命令。

Linux 没有用户级 systemd 时，可以在项目目录运行 `python3 wifi.py run` 前台启动，按 Ctrl+C 结束。前台模式使用同目录的 `.env`，缺省时读取 `.env.example`，日志直接显示在终端。用应用访问网站验证连接。

## 原理与边界

- **连接**　只在本机 `127.0.0.1` 监听，无需密码。支持普通 HTTP 和 HTTPS 使用的 CONNECT 隧道。HTTPS 内容由应用和网站端到端加密，工具无需安装证书。普通 HTTP 内容仍为明文。
- **出口**　Windows 用 Winsock 的 `IP_UNICAST_IF` 和 `IPV6_UNICAST_IF`，Linux 用 `SO_BINDTODEVICE`，macOS 用 `IP_BOUND_IF` 和 `IPV6_BOUND_IF`。通过本地代理发出的请求不会根据域名自动分流。强制全局隧道、网络过滤器或 VPN 的断网保护仍可能阻止连接。
- **域名**　默认通过 Wi-Fi 向阿里公共 DNS 的 HTTPS 接口查询域名，短时缓存结果。DNS 服务商会收到查询的域名。内网域名可能无法解析，请让企业内网应用沿用原网络。
- **范围**　适用于能设置 HTTP 代理的应用。SOCKS、UDP、QUIC、BT 和 Tailscale 设备路由需要各自的网络配置。只提供系统代理选项的应用建议保留原设置。
- **日志**　默认隐藏目标域名，记录连接类型、端口、网卡和耗时。连接日志最多保留三个约 1 MiB 的文件。开启域名记录后，分享日志前请先检查内容。

## 常见问题

**代理开了，应用还是超时？** 先运行 `python3 wifi.py check`。出现 502 时检查 Wi-Fi 和 DNS。若测试网站能打开，换成目标服务的公开地址再试。401 或 404 说明服务器给出了响应，业务授权和接口路径仍需单独检查。

**找不到 Wi-Fi 网卡？** 先按下表找到当前使用的无线网卡。把对应值填在安装命令的 `--interface` 后面，例如 `py -3 wifi.py install --interface 12`。已安装时也可以修改安装目录中的 `.env`，把 `WIFI_INTERFACE=` 后面填上对应值，再运行 `restart`。留空时自动识别。

| 系统 | 查询命令 | 填写示例 |
| --- | --- | --- |
| Windows | `Get-NetAdapter -Physical`，查看 Wi-Fi 的 ifIndex | `12` |
| Linux | `ip -br link`，查看无线网卡名 | `wlp2s0` |
| macOS | `networksetup -listallhardwareports`，查看 Wi-Fi 的 Device | `en0` |

**如何修改 DNS 或记录域名？** 在同一份 `.env` 中成对修改 `DOH_HOST` 和 `DOH_IP`。服务需提供带有效 TLS 证书的 `/resolve` JSON 接口，使用 IPv4 地址引导连接。把 `LOG_HOSTS=1` 可临时记录域名。修改后执行 `restart`。默认值见 [配置模板](.env.example)。

**启动失败？** 检查 Python 路径和端口占用。Windows 在任务计划程序查看上次运行结果，Linux 运行 `journalctl --user -u wifi-direct-proxy.service -n 30`，macOS 查看安装目录的 `startup.log`。更换 Python 后重新执行安装命令，更新登录服务中的解释器路径。

## 开发与反馈

运行 `python3 -m unittest -v` 可测试 HTTP POST、CONNECT 双向转发、防回环、非法请求和 DNS 回退。测试使用本机回环地址，无需联网。[三平台自动化测试](https://github.com/nixyme/wifi-direct-proxy/actions) 还会在独立环境中验证登录服务的安装、升级、停止、启动、重启与卸载。

欢迎在 [Issues](https://github.com/nixyme/wifi-direct-proxy/issues) 分享应用名称、macOS 版本、VPN 模式和切换前后的结果。请去掉账号、密钥和内部地址。

[MIT 许可证](LICENSE)
