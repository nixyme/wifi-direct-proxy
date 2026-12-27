"""Run the real service lifecycle on a clean CI runner using its loopback adapter."""

import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import startup  # noqa: E402


def command(*args):
    subprocess.run(
        [sys.executable, "-B", "wifi.py", *args], cwd=ROOT, check=True, timeout=90
    )


def main():
    interface = {"win32": "1", "linux": "lo", "darwin": "lo0"}[sys.platform]
    if startup.APP.exists() or startup.snapshot():
        raise RuntimeError("Requires a clean runner")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    command("install", "--interface", interface, "--port", str(port))
    try:
        command("status")
        command("stop")
        if startup.running():
            raise RuntimeError("Service did not stop")
        command("start")
        command("restart")
        command("install")
        if f"PORT={port}" not in (startup.APP / ".env").read_text():
            raise RuntimeError("Update did not preserve the port")
    finally:
        command("uninstall")
    if startup.APP.exists() or startup.snapshot():
        raise RuntimeError("Uninstall left files or a service behind")


if __name__ == "__main__":
    main()
