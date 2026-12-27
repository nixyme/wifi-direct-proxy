# Wi-Fi Direct Proxy · VPN et Wi-Fi : routage sélectif par application

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **Français** · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

[Site officiel](https://nixyme.github.io/wifi-direct-proxy/fr/) · [Télécharger](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [Signaler un problème](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

La transcription ou le téléchargement prend trop de temps ? Faites passer les connexions HTTP et HTTPS de cette application par votre carte Wi-Fi. Les autres gardent leurs réglages.

## Installer avec Codex

Collez cette demande dans Codex sur l’ordinateur qui hébergera le proxy.

```text
Installe Wi-Fi Direct Proxy depuis la dernière version publiée sur https://github.com/nixyme/wifi-direct-proxy. Lis le README et le script d’installation, vérifie le Wi-Fi, Python 3.9+ et curl, puis installe le service pour mon compte et teste-le avec status et check. Garde le VPN actif et conserve les réglages du système et des applications. Indique l’adresse du proxy, la carte utilisée et comment arrêter et relancer le service. Explique tout échec.
```

## Installation manuelle

Connectez-vous au Wi-Fi, téléchargez et décompressez le ZIP le plus récent, puis ouvrez un terminal dans ce dossier. Utilisez Python 3.9+ et curl avec un compte standard.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang fr
```

Le Planificateur de tâches lance le proxy à l’ouverture de session. Si la détection échoue, lancez `Get-NetAdapter -Physical` dans PowerShell et ajoutez `--interface 12` à `install` en remplaçant 12 par l’ifIndex de votre carte.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang fr
```

Linux utilise un service utilisateur systemd. Sans systemd, lancez `python3 wifi.py run` au premier plan. macOS utilise un LaunchAgent. Pour choisir la carte, ajoutez `--interface wlp2s0` ou `--interface en0` à `install` avec le nom réel de l’interface.

## Configurer une application

Choisissez HTTP même pour les sites HTTPS. Saisissez `http://127.0.0.1:18763` et laissez les identifiants vides. Si le port est occupé, ajoutez `--port 18764` à `install` et utilisez ce port dans l’application.

## Vérifier la connexion

Lancez une requête dans l’application puis exécutez `status` avec la même commande Python. Vérifiez l’interface dans le journal. Comparez le taux de réussite et le temps médian avec la commande ci-dessous en adaptant l’URL et le port.

```sh
python3 wifi.py status --lang fr
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang fr
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## Gérer le service

Remplacez `status` par `stop`, `start` ou `restart`. Réinstallez pour mettre à jour en conservant la configuration. Restaurez les réglages du proxy de l’application avant `uninstall`.

Le proxy écoute uniquement sur l’interface de bouclage et relaie TCP via HTTP et HTTPS CONNECT. Il utilise par défaut le DNS sur HTTPS d’AliDNS. UDP et SOCKS ne sont pas pris en charge. Un coupe-circuit VPN ou un tunnel obligatoire peut bloquer la connexion directe.
