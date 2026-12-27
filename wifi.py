#!/usr/bin/env python3
"""Manage the per-user macOS Wi-Fi proxy."""

import argparse
import os
import plistlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from relay import Config, LOOPBACK, serve

ROOT = Path(__file__).resolve().parent
LIBRARY = Path.home() / "Library"
APP = LIBRARY / "Application Support" / "WiFiDirectProxy"
LABEL = "io.github.wifidirect.proxy"
PLIST = LIBRARY / "LaunchAgents" / (LABEL + ".plist")
DOMAIN = f"gui/{os.getuid()}"
SERVICE = f"{DOMAIN}/{LABEL}"
LOG = APP / "proxy.log"


def launch(*args, check=True):
    return subprocess.run(
        ["/bin/launchctl", *args],
        check=check,
        timeout=15,
        capture_output=True,
        text=True,
    )


def running():
    return launch("print", SERVICE, check=False).returncode == 0


def stop():
    if running():
        launch("bootout", SERVICE)


def start(port):
    launch("enable", SERVICE)
    launch("bootstrap", DOMAIN, str(PLIST))
    for _ in range(40):
        if running() and listening(port):
            return
        time.sleep(0.1)
    raise RuntimeError(f"Proxy failed to start. Check {LOG}")


def listening(port):
    try:
        with socket.create_connection((LOOPBACK, port), timeout=1):
            return True
    except OSError:
        return False


def configuration():
    return Config.read(APP / ".env")


def agent():
    return plistlib.dumps(
        {
            "Label": LABEL,
            "ProgramArguments": [
                sys.executable,
                "-E",
                "-s",
                "-B",
                str(APP / "wifi.py"),
                "run",
            ],
            "WorkingDirectory": str(APP),
            "RunAtLoad": True,
            "KeepAlive": True,
            "ThrottleInterval": 10,
            "StandardErrorPath": str(APP / "startup.log"),
            "Umask": 0o077,
        }
    )


def install(port):
    if APP.is_symlink() or PLIST.is_symlink():
        raise ValueError("Refusing to overwrite a symlink")
    previous = APP.exists()
    if previous != PLIST.exists() or (
        previous and not (APP / ".env.example").is_file()
    ):
        raise ValueError(f"Unexpected installation state. Check {APP} and {PLIST}")
    if previous:
        known = {
            "wifi.py",
            "relay.py",
            ".env",
            ".env.example",
            "proxy.log",
            "proxy.log.1",
            "proxy.log.2",
            "startup.log",
            "__pycache__",
        }
        if any(item.name not in known for item in APP.iterdir()):
            raise ValueError(f"Move additional files out of {APP} before updating.")
    active = running()
    if active and not previous:
        raise ValueError("LaunchAgent already exists")
    old_port = configuration().port if active else None
    APP.parent.mkdir(parents=True, exist_ok=True)
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=APP.parent) as temp:
        stage = Path(temp) / "new"
        stage.mkdir(mode=0o700)
        for name in ("wifi.py", "relay.py", ".env.example"):
            shutil.copyfile(ROOT / name, stage / name)
        source = APP / ".env" if previous else ROOT / ".env"
        if not source.exists():
            source = ROOT / ".env.example"
        settings = source.read_text().splitlines()
        if port is not None:
            settings = [
                line for line in settings if line.split("=")[0].strip() != "PORT"
            ]
            settings.append(f"PORT={port}")
        (stage / ".env").write_text("\n".join(settings) + "\n")
        config = Config.read(stage / ".env")
        if listening(config.port) and not (active and config.port == old_port):
            raise ValueError(
                f"Port {config.port} is occupied. Choose --port 18764 or another free port."
            )
        backup = Path(temp) / "old"
        old_plist = PLIST.read_bytes() if previous else None
        stop()
        try:
            if previous:
                APP.rename(backup)
                for name in ("proxy.log", "proxy.log.1", "proxy.log.2", "startup.log"):
                    if (backup / name).is_file():
                        shutil.copyfile(backup / name, stage / name)
            stage.rename(APP)
            PLIST.write_bytes(agent())
            start(config.port)
        except Exception:
            stop()
            if APP.exists() and not stage.exists():
                APP.rename(stage)
            if previous:
                if backup.exists():
                    backup.rename(APP)
                PLIST.write_bytes(old_plist)
                if active:
                    start(old_port)
            else:
                PLIST.unlink(missing_ok=True)
            raise
    status()


def status():
    config = configuration()
    print(f"Proxy: http://{LOOPBACK}:{config.port}")
    print(f"Interface: {config.interface} | DNS: {config.doh_host}")
    print(f"LaunchAgent: {'loaded' if running() else 'stopped'}")
    print(f"Listener: {'reachable' if listening(config.port) else 'unavailable'}")
    print(f"Log: {LOG}")


def check(url):
    config = configuration()
    address = f"http://{LOOPBACK}:{config.port}"
    if not running() or not listening(config.port):
        raise RuntimeError("LaunchAgent not running. Run start first.")
    result = subprocess.run(
        [
            "/usr/bin/curl",
            "-q",
            "--proxy",
            address,
            "--noproxy",
            "",
            "--max-time",
            "20",
            "--silent",
            "--show-error",
            "--output",
            "/dev/null",
            "--write-out",
            "HTTP %{http_code} | total %{time_total}s",
            url,
        ],
        capture_output=True,
        text=True,
        timeout=22,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    print(f"{address} → {config.interface} → {result.stdout}")


def uninstall():
    if not PLIST.exists() and not APP.exists():
        print("Already removed.")
        return
    if not (APP / ".env.example").is_file() or APP.is_symlink() or PLIST.is_symlink():
        raise ValueError(f"Check installation at {APP}")
    stop()
    PLIST.unlink(missing_ok=True)
    for name in (
        "wifi.py",
        "relay.py",
        ".env",
        ".env.example",
        "proxy.log",
        "proxy.log.1",
        "proxy.log.2",
        "startup.log",
    ):
        (APP / name).unlink(missing_ok=True)
    cache = APP / "__pycache__"
    if cache.is_dir() and not cache.is_symlink():
        for bytecode in cache.glob("relay.*.pyc"):
            bytecode.unlink()
        if not any(cache.iterdir()):
            cache.rmdir()
    if not any(APP.iterdir()):
        APP.rmdir()
    print("Removed. Restore the original proxy settings in your apps.")


def main():
    parser = argparse.ArgumentParser(description="Wi-Fi Direct Proxy for macOS")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("install").add_argument("--port", type=int)
    actions.add_parser("check").add_argument(
        "url", nargs="?", default="https://example.com/"
    )
    for action in ("run", "status", "start", "stop", "restart", "uninstall"):
        actions.add_parser(action)
    args = parser.parse_args()
    if sys.platform != "darwin" or os.geteuid() == 0 or sys.version_info < (3, 9):
        parser.error("Use Python 3.9+ on macOS as a regular user, without sudo.")
    if args.action == "install":
        install(args.port)
    elif args.action == "run":
        serve(Config.read(ROOT / ".env"), LOG if ROOT == APP else None)
    elif args.action == "uninstall":
        uninstall()
    elif args.action == "check":
        check(args.url)
    elif args.action == "status":
        status()
    elif args.action == "stop":
        stop()
        print("Stopped. Run start to resume.")
    else:
        port = configuration().port
        if args.action == "restart":
            stop()
        if not running():
            start(port)
        status()


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        ValueError,
        KeyError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:
        print(getattr(error, "stderr", "") or str(error), file=sys.stderr)
        sys.exit(1)
