# Wi-Fi Direct Proxy · Раздельное туннелирование VPN для приложений через Wi-Fi

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · **Русский**

[Сайт](https://nixyme.github.io/wifi-direct-proxy/ru/) · [Скачать](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [Сообщить об ошибке](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

Транскрипция или загрузка прерывается по тайм-ауту? Направьте HTTP- и HTTPS-запросы этого приложения через беспроводной адаптер. Настройки остальных приложений сохранятся.

## Установка с Codex

Вставьте этот запрос в Codex на компьютере, где будет работать прокси.

```text
Установи Wi-Fi Direct Proxy из последнего выпуска на https://github.com/nixyme/wifi-direct-proxy. Прочитай README и скрипт установки, проверь Wi-Fi, Python 3.9+ и curl, установи службу для моего пользователя и проверь её командами status и check. Сохрани подключение VPN, настройки системы и приложений. Укажи адрес прокси, адаптер и способы остановки и перезапуска. Объясни причины ошибок.
```

## Ручная установка

Подключитесь к Wi-Fi, скачайте и распакуйте последний ZIP-архив, откройте терминал в этой папке. Используйте Python 3.9+ и curl от имени обычного пользователя.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang ru
```

Планировщик заданий запускает прокси при входе в систему. Если адаптер не найден, выполните `Get-NetAdapter -Physical` в PowerShell и добавьте `--interface 12` к `install`, заменив 12 на ifIndex адаптера.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang ru
```

В Linux используется пользовательская служба systemd. Без systemd запустите `python3 wifi.py run` в терминале. В macOS используется LaunchAgent. Для выбора интерфейса добавьте к `install` параметр `--interface wlp2s0` или `--interface en0` с фактическим именем адаптера.

## Настройка приложения

Выберите HTTP даже для сайтов HTTPS. Введите `http://127.0.0.1:18763` и оставьте поля авторизации пустыми. Если порт занят, добавьте `--port 18764` к `install` и укажите этот порт в приложении.

## Проверка соединения

Отправьте запрос из приложения и выполните `status` той же командой Python. Проверьте интерфейс в журнале. Сравните долю успешных запросов и медианное время с помощью команды ниже, изменив URL и порт.

```sh
python3 wifi.py status --lang ru
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang ru
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## Управление службой

Вместо `status` используйте `stop`, `start` или `restart`. Повторная установка обновит службу с сохранением настроек. Перед `uninstall` восстановите исходные настройки прокси в приложении.

Прокси принимает запросы только на loopback и передаёт TCP через HTTP и HTTPS CONNECT. По умолчанию используется DNS через HTTPS от AliDNS. UDP и SOCKS не поддерживаются. Блокировка при разрыве VPN или обязательный туннель могут помешать прямому подключению.
