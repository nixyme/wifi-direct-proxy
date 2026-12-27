# Wi-Fi Direct Proxy · Túnel dividido por aplicación con VPN y Wi-Fi

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [Français](README.fr.md) · **Español** · [Deutsch](README.de.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md) · [Русский](README.ru.md)

[Sitio web](https://nixyme.github.io/wifi-direct-proxy/es/) · [Descargar](https://github.com/nixyme/wifi-direct-proxy/releases/latest) · [Informar de un problema](https://github.com/nixyme/wifi-direct-proxy/issues) · [MIT](LICENSE)

¿Se interrumpen las transcripciones o las descargas? Envía el tráfico HTTP y HTTPS de esa aplicación por el adaptador inalámbrico. Las demás conservan su configuración.

## Instalar con Codex

Pega esta instrucción en Codex en el equipo donde se ejecutará el proxy.

```text
Instala Wi-Fi Direct Proxy desde la última versión de https://github.com/nixyme/wifi-direct-proxy. Lee el README y el instalador, comprueba el Wi-Fi, Python 3.9+ y curl, instala para mi usuario y verifica el servicio con status y check. Mantén la VPN activa y conserva la configuración del sistema y de las aplicaciones. Indica la dirección del proxy, el adaptador y cómo detener y reiniciar el servicio. Explica cualquier error.
```

## Instalación manual

Conéctate al Wi-Fi, descarga y descomprime el ZIP más reciente y abre una terminal en esa carpeta. Usa Python 3.9+ y curl con una cuenta normal.

### Windows 10/11

```powershell
py -3 wifi.py install
py -3 wifi.py check --lang es
```

El Programador de tareas inicia el proxy al iniciar sesión. Si falla la detección, ejecuta `Get-NetAdapter -Physical` en PowerShell y añade `--interface 12` a `install`, cambiando 12 por el ifIndex de tu adaptador.

### Linux · macOS

```sh
python3 wifi.py install
python3 wifi.py check --lang es
```

Linux usa un servicio de usuario de systemd. Sin systemd, ejecuta `python3 wifi.py run` en primer plano. macOS usa un LaunchAgent. Para elegir la interfaz, añade `--interface wlp2s0` o `--interface en0` a `install` con el nombre real del adaptador.

## Configura una aplicación

Selecciona HTTP incluso para sitios HTTPS. Introduce `http://127.0.0.1:18763` y deja las credenciales en blanco. Si el puerto está ocupado, añade `--port 18764` a `install` y usa ese puerto en la aplicación.

## Comprueba la conexión

Haz una petición en la aplicación y ejecuta `status` con el mismo comando de Python. Revisa la interfaz en el registro. Compara la tasa de éxito y la mediana de los tiempos con el siguiente comando, ajustando la URL y el puerto.

```sh
python3 wifi.py status --lang es
python3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

```powershell
py -3 wifi.py status --lang es
py -3 benchmark.py https://example.com/ --rounds 10 --port 18763
```

## Gestiona el servicio

Sustituye `status` por `stop`, `start` o `restart`. Reinstala para actualizar sin perder la configuración. Restaura los ajustes originales del proxy de la aplicación antes de ejecutar `uninstall`.

El proxy solo escucha en la interfaz de bucle local y reenvía TCP mediante HTTP y HTTPS CONNECT. Usa DNS sobre HTTPS de AliDNS por defecto. No admite UDP ni SOCKS. El bloqueo de la VPN o un túnel obligatorio pueden impedir la conexión directa.
