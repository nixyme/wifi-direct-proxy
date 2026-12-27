# Wi-Fi Direct Proxy · Tunelamento dividido por aplicativo com VPN e Wi-Fi

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · **Português (Brasil)** · [한국어](README.ko.md) · [Русский](README.ru.md)

[Site oficial](https://nixyme.github.io/wifi-direct-proxy/pt-BR/) · [Baixar](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [Relatar problema](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

A transcrição ou o download sempre expira? Direcione as conexões HTTP e HTTPS desse aplicativo pelo adaptador sem fio. Os demais mantêm suas configurações.

## Instalar com o Codex

Cole esta instrução no Codex no computador que vai executar o proxy.

```text
Instale o Wi-Fi Direct Proxy usando a versão mais recente de https://github.com/nixyme/wifi-direct-proxy. Leia o README e o instalador, verifique Wi-Fi, Python 3.9+ e curl, instale para meu usuário e teste com status e check. Mantenha a VPN conectada e preserve as configurações do sistema e dos aplicativos. Informe o endereço do proxy, o adaptador e como parar e reiniciar o serviço. Explique qualquer falha.
```

## Instalação manual

Conecte-se ao Wi-Fi, baixe e extraia o ZIP mais recente e abra um terminal na pasta. Use Python 3.9+ e curl com uma conta comum.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang pt-BR
```

O Agendador de Tarefas inicia o proxy ao entrar na sessão. Se a detecção falhar, execute `Get-NetAdapter -Physical` no PowerShell e acrescente `--interface 12` a `install`, substituindo 12 pelo ifIndex do adaptador.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang pt-BR
```

O Linux usa um serviço de usuário do systemd. Sem systemd, execute `python3 wifi.py run` em primeiro plano. O macOS usa um LaunchAgent. Para selecionar a interface, acrescente `--interface wlp2s0` ou `--interface en0` a `install` com o nome real do adaptador.

## Configurar um aplicativo

Selecione HTTP mesmo para sites HTTPS. Digite `http://127.0.0.1:18763` e deixe as credenciais em branco. Se a porta estiver ocupada, acrescente `--port 18764` a `install` e use essa porta no aplicativo.

## Verificar a conexão

Faça uma requisição no aplicativo e execute `status` com o mesmo comando do Python. Confira a interface no log. Compare a taxa de sucesso e a mediana dos tempos com o comando abaixo, ajustando a URL e a porta.

```sh
python3 wifi.py status --lang pt-BR
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang pt-BR
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## Gerenciar o serviço

Substitua `status` por `stop`, `start` ou `restart`. Reinstale para atualizar e manter a configuração. Restaure as configurações originais do proxy no aplicativo antes de executar `uninstall`.

O proxy escuta apenas na interface de loopback e encaminha TCP via HTTP e HTTPS CONNECT. O padrão é DNS sobre HTTPS da AliDNS. UDP e SOCKS não são compatíveis. Um bloqueio da VPN ou túnel obrigatório pode impedir a conexão direta.
