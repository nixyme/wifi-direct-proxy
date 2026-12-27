"""Run the real service lifecycle on a clean CI runner using its loopback adapter."""

import http.server
import socket
import subprocess
import sys
import threading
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
        command("status", "--lang", "ja")
        with http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), http.server.SimpleHTTPRequestHandler
        ) as origin:
            worker = threading.Thread(target=origin.serve_forever, daemon=True)
            worker.start()
            try:
                command("check", f"http://127.0.0.1:{origin.server_port}/README.md")
            finally:
                origin.shutdown()
        command("stop")
        if startup.running():
            raise RuntimeError("Service did not stop")
        command("start")
        command("restart")
        command("--lang", "fr", "install")
        if not (startup.APP / "messages.py").is_file():
            raise RuntimeError("Installed translations are missing")
        if f"PORT={port}" not in (startup.APP / ".env").read_text():
            raise RuntimeError("Update did not preserve the port")
    finally:
        command("uninstall")
    if startup.APP.exists() or startup.snapshot():
        raise RuntimeError("Uninstall left files or a service behind")


if __name__ == "__main__":
    main()
