# Wi-Fi Direct Proxy · VPN-Split-Tunneling für einzelne Apps über WLAN

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · **Deutsch** · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

[Website](https://nixyme.github.io/wifi-direct-proxy/de/) · [Download](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [Problem melden](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

Brechen Transkriptionen oder Downloads wegen Zeitüberschreitung ab? Leiten Sie den HTTP- und HTTPS-Verkehr der betroffenen App über den WLAN-Adapter. Andere Apps behalten ihre Einstellungen.

## Mit Codex installieren

Fügen Sie diese Anweisung in Codex auf dem Rechner ein, auf dem der Proxy laufen soll.

```text
Installiere Wi-Fi Direct Proxy aus der neuesten Version auf https://github.com/nixyme/wifi-direct-proxy. Lies die README und das Installationsskript, prüfe WLAN, Python 3.9+ und curl, installiere für mein Benutzerkonto und teste mit status und check. Lass das VPN aktiv und behalte die System- und App-Einstellungen bei. Nenne die Proxy-Adresse, den Adapter und die Befehle zum Stoppen und Neustarten. Erkläre mögliche Fehler.
```

## Manuelle Installation

Verbinden Sie sich mit dem WLAN, laden Sie die aktuelle ZIP-Datei herunter und entpacken Sie sie. Öffnen Sie dort ein Terminal und verwenden Sie Python 3.9+ und curl als normaler Benutzer.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang de
```

Die Aufgabenplanung startet den Proxy bei der Anmeldung. Falls die Erkennung fehlschlägt, führen Sie `Get-NetAdapter -Physical` in PowerShell aus und ergänzen Sie `install` um `--interface 12`. Ersetzen Sie 12 durch den ifIndex des Adapters.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang de
```

Linux nutzt einen systemd-Benutzerdienst. Ohne systemd starten Sie `python3 wifi.py run` im Vordergrund. macOS nutzt einen LaunchAgent. Ergänzen Sie `install` um `--interface wlp2s0` oder `--interface en0` und verwenden Sie den tatsächlichen Schnittstellennamen.

## Eine App konfigurieren

Wählen Sie auch für HTTPS-Webseiten HTTP. Geben Sie `http://127.0.0.1:18763` ein und lassen Sie die Anmeldedaten leer. Ist der Port belegt, ergänzen Sie `install` um `--port 18764` und verwenden Sie diesen Port in der App.

## Verbindung prüfen

Senden Sie eine Anfrage in der App und rufen Sie `status` mit demselben Python-Befehl auf. Prüfen Sie die Schnittstelle im Protokoll. Vergleichen Sie Erfolgsquote und Median der Antwortzeiten mit dem folgenden Befehl. Passen Sie URL und Port an.

```sh
python3 wifi.py status --lang de
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang de
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## Dienst verwalten

Ersetzen Sie `status` durch `stop`, `start` oder `restart`. Eine erneute Installation aktualisiert den Dienst und behält die Konfiguration bei. Stellen Sie vor `uninstall` die ursprünglichen Proxy-Einstellungen der App wieder her.

Der Proxy lauscht nur auf Loopback und leitet TCP über HTTP und HTTPS CONNECT weiter. Standardmäßig verwendet er DNS über HTTPS von AliDNS. UDP und SOCKS werden nicht unterstützt. Ein VPN-Kill-Switch oder erzwungener Tunnel kann direkte Verbindungen blockieren.
