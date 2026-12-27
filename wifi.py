#!/usr/bin/env python3
"""Manage the per-user Wi-Fi proxy."""

import argparse
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import startup
from startup import APP, LOG, running, stop
from relay import Config, LOOPBACK, serve

ROOT = Path(__file__).resolve().parent


def start(port):
    startup.start()
    for _ in range(100):
        if listening(port) and running():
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


FILES = ("wifi.py", "relay.py", "network.py", "startup.py", ".env.example")
LOGS = ("proxy.log", "proxy.log.1", "proxy.log.2", "startup.log")


def move_installation(destination):
    # Task Scheduler can report Ready before Windows releases the log file.
    deadline = time.monotonic() + 5
    while True:
        try:
            APP.rename(destination)
            return
        except PermissionError as error:
            if (
                getattr(error, "winerror", None) not in (5, 32)
                or time.monotonic() >= deadline
            ):
                raise
            time.sleep(0.1)


def install(port, interface):
    if APP.is_symlink():
        raise ValueError("Refusing to overwrite a symlink")
    old_definition = startup.snapshot()
    previous = APP.exists()
    if previous != bool(old_definition) or (
        previous and not (APP / ".env.example").is_file()
    ):
        raise ValueError(
            f"Unexpected installation state. Check {APP} and login service."
        )
    if previous:
        known = {*FILES, *LOGS, ".env", "__pycache__"}
        if any(item.name not in known for item in APP.iterdir()):
            raise ValueError(f"Move additional files out of {APP} before updating.")
    active = running()
    if active and not previous:
        raise ValueError("Login service already exists")
    old_port = configuration().port if active else None
    APP.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=APP.parent) as temp:
        stage = Path(temp) / "new"
        stage.mkdir(mode=0o700)
        for name in FILES:
            shutil.copyfile(ROOT / name, stage / name)
        source = APP / ".env" if previous else ROOT / ".env"
        if not source.exists():
            source = ROOT / ".env.example"
        settings = source.read_text().splitlines()
        if interface is not None:
            settings = [
                line
                for line in settings
                if line.split("=")[0].strip() != "WIFI_INTERFACE"
            ]
            settings.append(f"WIFI_INTERFACE={interface}")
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
        stop()
        try:
            if previous:
                move_installation(backup)
                for name in LOGS:
                    if (backup / name).is_file():
                        shutil.copyfile(backup / name, stage / name)
            stage.rename(APP)
            startup.register()
            start(config.port)
        except Exception:
            stop()
            if APP.exists() and not stage.exists():
                move_installation(stage)
            if previous:
                if backup.exists():
                    backup.rename(APP)
                startup.register(old_definition)
                if active:
                    start(old_port)
            else:
                startup.unregister()
            raise
    status()


def status():
    config = configuration()
    print(f"Proxy: http://{LOOPBACK}:{config.port}")
    print(f"Interface: {config.interface} | DNS: {config.doh_host}")
    print(f"Service: {'loaded' if running() else 'stopped'}")
    print(f"Listener: {'reachable' if listening(config.port) else 'unavailable'}")
    print(f"Log: {LOG}")


def check(url):
    config = configuration()
    address = f"http://{LOOPBACK}:{config.port}"
    if not running() or not listening(config.port):
        raise RuntimeError("Service not running. Run start first.")
    result = subprocess.run(
        [
            "curl.exe" if sys.platform == "win32" else "curl",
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
            os.devnull,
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
    print(f"{address} -> {config.interface} -> {result.stdout}")


def uninstall():
    if not APP.exists() and not startup.snapshot():
        print("Already removed.")
        return
    if not (APP / ".env.example").is_file() or APP.is_symlink():
        raise ValueError(f"Check installation at {APP}")
    stop()
    startup.unregister()
    for name in (*FILES, *LOGS, ".env"):
        (APP / name).unlink(missing_ok=True)
    cache = APP / "__pycache__"
    if cache.is_dir() and not cache.is_symlink():
        for bytecode in cache.glob("*.pyc"):
            if bytecode.name.split(".")[0] + ".py" not in FILES:
                continue
            bytecode.unlink()
        if not any(cache.iterdir()):
            cache.rmdir()
    if not any(APP.iterdir()):
        APP.rmdir()
    print("Removed. Restore the original proxy settings in your apps.")


def main():
    parser = argparse.ArgumentParser(description="Wi-Fi Direct Proxy for macOS")
    actions = parser.add_subparsers(dest="action", required=True)
    installer = actions.add_parser("install")
    installer.add_argument("--port", type=int)
    installer.add_argument("--interface", help="Interface name or Windows ifIndex")
    actions.add_parser("check").add_argument(
        "url", nargs="?", default="https://example.com/"
    )
    for action in ("run", "status", "start", "stop", "restart", "uninstall"):
        actions.add_parser(action)
    args = parser.parse_args()
    if sys.platform not in ("darwin", "linux", "win32") or sys.version_info < (3, 9):
        parser.error("Use Python 3.9+ on macOS, Linux or Windows.")
    if sys.platform != "win32" and os.geteuid() == 0:
        parser.error("Run as a regular user without sudo.")
    if args.action == "install":
        install(args.port, args.interface)
    elif args.action == "run":
        path = ROOT / ".env"
        if ROOT != APP and not path.exists():
            path = ROOT / ".env.example"
        serve(Config.read(path), LOG if ROOT == APP else None)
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
