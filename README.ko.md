# Wi-Fi Direct Proxy · VPN 앱별 분할 터널링과 Wi-Fi 직접 연결

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · **한국어** · [Русский](README.ru.md)

[공식 사이트](https://nixyme.github.io/wifi-direct-proxy/ko/) · [다운로드](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [문제 신고](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

음성 텍스트 변환이나 다운로드가 자꾸 시간 초과되나요? 해당 앱의 HTTP 및 HTTPS 연결을 무선 어댑터로 보내세요. 다른 앱은 기존 네트워크 설정을 유지합니다.

## Codex로 설치

프록시를 실행할 컴퓨터에서 Codex를 열고 다음 요청을 붙여넣으세요.

```text
https://github.com/nixyme/wifi-direct-proxy 에서 최신 정식 버전을 받아 README와 설치 스크립트를 읽어 주세요. Wi-Fi, Python 3.9 이상, curl을 확인한 후 현재 사용자용 Wi-Fi Direct Proxy를 설치하고 status와 check로 검증해 주세요. VPN 연결과 시스템 및 앱 설정은 그대로 유지해 주세요. 프록시 주소, 어댑터, 중지 및 재시작 방법을 알려 주세요. 실패하면 원인을 설명해 주세요.
```

## 수동 설치

Wi-Fi에 연결하고 최신 ZIP 파일을 내려받아 압축을 푼 후 해당 폴더에서 터미널을 여세요. 일반 사용자 계정으로 Python 3.9 이상과 curl을 사용하세요.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang ko
```

작업 스케줄러에서 로그인 시 프록시를 시작합니다. 자동 감지에 실패하면 PowerShell에서 `Get-NetAdapter -Physical`을 실행하세요. `install` 뒤에 `--interface 12`를 추가하고 12를 어댑터의 ifIndex로 바꾸세요.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang ko
```

Linux는 systemd 사용자 서비스를 사용합니다. systemd가 없으면 `python3 wifi.py run`을 포그라운드에서 실행하세요. macOS는 LaunchAgent를 사용합니다. 인터페이스를 선택하려면 `install` 뒤에 `--interface wlp2s0` 또는 `--interface en0`을 추가하고 실제 이름으로 바꾸세요.

## 앱 설정

HTTPS 사이트에도 HTTP를 선택하세요. `http://127.0.0.1:18763`을 입력하고 계정과 비밀번호는 비워 두세요. 포트가 사용 중이면 `install`에 `--port 18764`를 추가하고 앱에도 이 포트를 입력하세요.

## 연결 확인

앱에서 요청을 보낸 후 같은 Python 명령으로 `status`를 실행하세요. 로그에서 인터페이스를 확인하세요. 아래 명령에서 URL과 포트를 바꿔 성공률과 소요 시간의 중앙값을 비교하세요.

```sh
python3 wifi.py status --lang ko
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang ko
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## 서비스 관리

`status` 대신 `stop`, `start` 또는 `restart`를 사용하세요. 다시 설치하면 기존 설정을 유지하면서 업데이트됩니다. `uninstall`을 실행하기 전에 앱의 원래 프록시 설정을 복원하세요.

프록시는 루프백에서만 수신하고 HTTP와 HTTPS CONNECT를 통해 TCP 연결을 전달합니다. 기본 DNS over HTTPS는 AliDNS입니다. UDP와 SOCKS는 지원하지 않습니다. VPN 킬 스위치나 강제 터널이 직접 연결을 차단할 수 있습니다.
