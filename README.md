# Wi-Fi Direct Proxy · Mac 应用直连助手

## 用 Codex 自动安装并启动

在要使用代理的 **Mac 上打开 Codex 桌面版或 CLI**，选择本机工作目录，把下面整段复制到对话中发送。无需提前下载项目。安装完成后，把 Codex 返回的地址填进[应用的手动代理设置](#2-只改需要直连的应用)。

```text
请在这台 Mac 上帮我安装并启动 Wi-Fi Direct Proxy，设置为当前用户登录后自动运行。请直接执行和验证，遇到需要我授权的操作时再提示我。

1. 检查 macOS、Wi-Fi 连接和 Python 3.9+。从 https://github.com/nixyme/wifi-direct-proxy 获取最新正式版，使用独立目录，避免覆盖已有文件。先读 README 和安装脚本。
2. 保持 VPN 连接，不改系统或其他应用的代理设置，不用 sudo。若本项目已安装，保留已有配置并启动服务。首次安装时运行 python3 wifi.py install。若 18763 已被占用，保留原服务，选一个空闲端口并用 --port 指定。
3. 运行 python3 wifi.py status 和 python3 wifi.py check，核对服务状态、实际端口、Wi-Fi 网卡和网站响应。若失败，检查日志并尝试修复。仍无法启动时，告诉我具体原因和需要我做的操作。
4. 验证成功后，给我一个可以直接复制到应用里的完整 HTTP 代理地址，注明账号和密码留空，并告诉我如何暂停和恢复服务。
```

## 为什么要给应用单独选出口

![指定应用通过本机 HTTP 代理走 Wi-Fi，其他应用沿用原有网络规则](docs/routes.png)

**VPN 一直开着，语音输入却时好时坏？** 如果关掉 VPN 就能恢复，可以只给出问题的应用换一条连接路径。这个小工具在 Mac 上启动一个本机 HTTP 代理，把应用交给它的 TCP 连接绑定到 Wi-Fi 网卡。其他应用继续使用原来的网络设置。

项目源自一次闪电说的故障排查。语音服务偶尔卡在 TLS 握手，录完一句话却等不到文字。把闪电说的手动代理指向本机后，火山语音、DeepSeek 和小米 MiMo 都完成了实际转写。这个案例使用的是项目的前身。[查看适用场景与实测数据](#效果如何)

## 三步开始

### 1. 安装

需要一台已连接 Wi-Fi 的 Mac 和 Python 3.9 或更高版本。先在终端运行 `python3 --version`。没有 Python 时可从 [Python 官网](https://www.python.org/downloads/macos/) 安装。工具只用标准库和 macOS 自带的命令，无需 sudo。

[下载 v1.0.1 ZIP](https://github.com/nixyme/wifi-direct-proxy/archive/refs/tags/v1.0.1.zip) 并解压。打开终端，输入 `cd `（末尾留一个空格），把解压后的文件夹拖进终端，按回车。也可以用 Git 获取同一版本。

```sh
git clone --branch v1.0.1 https://github.com/nixyme/wifi-direct-proxy.git
cd wifi-direct-proxy
```

在项目目录运行下面两行。安装器会复制脚本到当前用户的资源库，并注册登录自启动。

```sh
python3 wifi.py install
python3 wifi.py check
```

看到 `Listener: reachable` 和 `HTTP 200`，说明本机代理已启动，测试网站也能访问。若默认端口已被占用，运行 `python3 wifi.py install --port 18764`，后续在应用里填实际端口。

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

以闪电说为例，录一句话，确认文字正常出现。再看最近几条连接记录。

```sh
tail -n 8 "$HOME/Library/Application Support/WiFiDirectProxy/proxy.log"
```

录音时出现 `connected CONNECT` 和 `interface=en0`，说明代理已通过指定网卡建立连接。网卡名以你自己的 Mac 为准。日志中的 `setup_ms` 是 DNS 查询和 TCP 建连耗时，完整转写时间还取决于服务端。

## 效果如何

![百度原路径 164.7 毫秒，Wi-Fi 代理 91.3 毫秒。example.com 原路径 296.9 毫秒，Wi-Fi 代理 1042.8 毫秒](docs/benchmark.png)

同一台 Mac 在 VPN 保持连接时，百度这一轮的中位耗时缩短了约 **45%**，而 example.com 明显变慢。两条路径在两组测试中均全部成功。**最有价值的用法是给经常超时的应用换路，再看它是否更稳定。**

测试于 2026-12-27 在 macOS 27.2.1 上完成。原路径使用 curl 的默认网络设置。每轮交替请求同一网址，采用 HTTP/1.1，每次建立新连接，统计成功请求的总耗时中位数。网络环境、DNS 和服务端节点都会影响结果。

在自己电脑上复测，换成应用常用的公开网址即可。若改过代理端口，请加上 `--port 18764`。

```sh
python3 benchmark.py https://www.baidu.com/ --rounds 16
python3 benchmark.py https://example.com/ --rounds 10
```

## 自启动与日常管理

安装后，macOS 在**当前用户登录时**启动代理。进程意外退出时，launchd 会重新拉起它。关机后需要先登录桌面。安装目录独立于下载目录，保留 Python 解释器即可。

| 操作 | 在项目目录执行 |
| --- | --- |
| 查看端口、网卡和运行状态 | `python3 wifi.py status` |
| 检查指定网站 | `python3 wifi.py check https://www.baidu.com/` |
| 暂停到下次登录 | `python3 wifi.py stop` |
| 立即启动 | `python3 wifi.py start` |
| 修改配置后重启 | `python3 wifi.py restart` |
| 升级并保留配置 | 在新版本目录运行 `python3 wifi.py install` |
| 卸载 | 先恢复应用原有代理设置，再运行 `python3 wifi.py uninstall` |

卸载会移除本工具的 LaunchAgent、安装文件、配置和日志。删除下载目录后，仍可使用安装目录里的管理脚本。

```sh
python3 "$HOME/Library/Application Support/WiFiDirectProxy/wifi.py" status
```

## 原理与边界

- **连接**　只在本机 `127.0.0.1` 监听，无需密码。支持普通 HTTP 和 HTTPS 使用的 CONNECT 隧道。HTTPS 内容由应用和网站端到端加密，工具无需安装证书。普通 HTTP 内容仍为明文。
- **出口**　macOS 的 `IP_BOUND_IF` 和 `IPV6_BOUND_IF` 将连接绑定到指定网卡。通过本地代理发出的请求不会根据域名自动分流。强制全局隧道、网络过滤器或 VPN 的断网保护仍可能阻止连接。
- **域名**　默认通过 Wi-Fi 向阿里公共 DNS 的 HTTPS 接口查询域名，短时缓存结果。DNS 服务商会收到查询的域名。内网域名可能无法解析，请让企业内网应用沿用原网络。
- **范围**　适用于能设置 HTTP 代理的应用。SOCKS、UDP、QUIC、BT 和 Tailscale 设备路由需要各自的网络配置。只提供系统代理选项的应用建议保留原设置。
- **日志**　默认隐藏目标域名，记录连接类型、端口、网卡和耗时。连接日志最多保留三个约 1 MiB 的文件。开启域名记录后，分享日志前请先检查内容。

## 常见问题

**代理开了，应用还是超时？** 先运行 `python3 wifi.py check`。出现 502 时检查 Wi-Fi 和 DNS。若测试网站能打开，换成目标服务的公开地址再试。401 或 404 说明服务器给出了响应，业务授权和接口路径仍需单独检查。

**找不到 Wi-Fi 网卡？** 运行 `networksetup -listallhardwareports`，找到 Wi-Fi 下的 Device。编辑安装目录的 `.env`，把 `WIFI_INTERFACE=` 改为实际值，如 `WIFI_INTERFACE=en0`，再重启。留空时自动识别。

**如何修改 DNS 或记录域名？** 在同一份 `.env` 中成对修改 `DOH_HOST` 和 `DOH_IP`。服务需提供带有效 TLS 证书的 `/resolve` JSON 接口，使用 IPv4 地址引导连接。把 `LOG_HOSTS=1` 可临时记录域名。修改后执行 `restart`。默认值见 [配置模板](.env.example)。

**启动失败？** 检查 Python 路径和端口占用，查看安装目录的 `startup.log`。升级或更换 Python 后重新执行安装命令，更新 LaunchAgent 中的解释器路径。

## 开发与反馈

运行 `python3 -m unittest -v` 可在 Mac 上测试 HTTP POST、CONNECT 双向转发、防回环、非法请求和 DNS 回退。测试使用本机回环地址，无需联网。

欢迎在 [Issues](https://github.com/nixyme/wifi-direct-proxy/issues) 分享应用名称、macOS 版本、VPN 模式和切换前后的结果。请去掉账号、密钥和内部地址。

[MIT 许可证](LICENSE)
