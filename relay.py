"""Local HTTP and CONNECT proxy with per-interface TCP and DNS."""

import http.client
import http.server
import ipaddress
import json
import logging
from logging.handlers import RotatingFileHandler
import re
import select
import socket
import ssl
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from network import bind_interface, interface_index, wifi_interface

LOOPBACK = "127.0.0.1"
MAX_CONNECTIONS = 64
HOSTNAME = re.compile(
    r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
    re.I | re.ASCII,
)


@dataclass(frozen=True)
class Config:
    interface: str
    port: int
    doh_host: str
    doh_ip: str
    log_hosts: bool

    @classmethod
    def read(cls, path: Path):
        values = {}
        for line in path.read_text().splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
        interface = values["WIFI_INTERFACE"] or wifi_interface()
        interface_index(interface)
        port = int(values["PORT"])
        if not 1024 <= port <= 65535:
            raise ValueError("PORT must be between 1024 and 65535")
        if not HOSTNAME.fullmatch(values["DOH_HOST"]):
            raise ValueError("Invalid DOH_HOST")
        if values["LOG_HOSTS"] not in ("0", "1"):
            raise ValueError("LOG_HOSTS must be 0 or 1")
        return cls(
            interface,
            port,
            values["DOH_HOST"],
            str(ipaddress.IPv4Address(values["DOH_IP"])),
            values["LOG_HOSTS"] == "1",
        )


def dns_request(config, host, record_type):
    if sys.platform != "darwin":
        # Connect to the bootstrap IP directly, but verify the DNS provider's TLS name.
        query = urlencode({"name": host, "type": record_type})
        context = ssl.create_default_context()
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw:
            raw.settimeout(4)
            bind_interface(raw, config.interface)
            raw.connect((config.doh_ip, 443))
            with context.wrap_socket(
                raw, server_hostname=config.doh_host
            ) as connection:
                request = f"GET /resolve?{query} HTTP/1.1\r\nHost: {config.doh_host}\r\nConnection: close\r\n\r\n"
                connection.sendall(request.encode("ascii"))
                with http.client.HTTPResponse(connection) as response:
                    response.begin()
                    if response.status != 200:
                        raise LookupError(f"DNS HTTP {response.status}")
                    return response.read(65536)
    return subprocess.check_output(
        [
            "/usr/bin/curl",
            "-q",
            "--noproxy",
            "*",
            "-fsS",
            "--max-time",
            "4",
            "--interface",
            config.interface,
            "--resolve",
            f"{config.doh_host}:443:{config.doh_ip}",
            "--get",
            "--data-urlencode",
            f"name={host}",
            "--data-urlencode",
            f"type={record_type}",
            f"https://{config.doh_host}/resolve",
        ],
        timeout=5,
        stderr=subprocess.DEVNULL,
    )


@lru_cache(maxsize=256)
def lookup(config, host, record_type, time_window):
    # The time window limits cache age even for long-running clients.
    result = json.loads(dns_request(config, host, record_type))
    if not isinstance(result, dict) or not isinstance(result.get("Answer"), list):
        raise LookupError("Missing DNS answer")
    records = result["Answer"]
    code = 1 if record_type == "A" else 28
    addresses = [
        ipaddress.ip_address(r.get("data"))
        for r in records
        if isinstance(r, dict) and r.get("type") == code
    ]
    if not addresses:
        raise LookupError(f"No {record_type} records")
    return tuple(dict.fromkeys(addresses))


def addresses_for(config, host):
    try:
        literal = ipaddress.ip_address(host)
    except ValueError:
        for record_type in ("A", "AAAA"):
            try:
                yield from lookup(
                    config, host, record_type, int(time.monotonic() // 20)
                )
            except (
                LookupError,
                ValueError,
                OSError,
                subprocess.SubprocessError,
                http.client.HTTPException,
            ):
                continue
    else:
        yield literal


def connect_direct(config, host, port):
    last_error = None
    for address in addresses_for(config, host):
        address = getattr(address, "ipv4_mapped", None) or address
        if address.is_loopback and port == config.port:
            raise OSError("Proxy loop")
        family = socket.AF_INET6 if address.version == 6 else socket.AF_INET
        with socket.socket(family, socket.SOCK_STREAM) as upstream:
            upstream.settimeout(3)
            bind_interface(upstream, config.interface)
            try:
                upstream.connect((str(address), port))
            except OSError as error:
                last_error = error
                continue
            return upstream.dup()
    if last_error:
        raise last_error
    raise OSError("DNS lookup failed")


def parse_target(path, tunnel):
    target = urlsplit("//" + path if tunnel else path)
    host = target.hostname
    port = target.port
    if (
        not host
        or target.username is not None
        or "#" in path
        or port == 0
        or (not tunnel and target.scheme != "http")
        or (tunnel and (not port or target.path or "?" in path))
    ):
        raise ValueError("Invalid target")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        host = host.rstrip(".").encode("idna").decode("ascii")
        if not HOSTNAME.fullmatch(host):
            raise ValueError("Invalid host")
    return target, host, port or 80


def transfer(client, upstream):
    readers = [client, upstream]
    while readers:
        ready, _, _ = select.select(readers, [], [], 300)
        if not ready:
            return
        for source in ready:
            destination = upstream if source is client else client
            data = source.recv(65536)
            if data:
                destination.sendall(data)
            else:
                readers.remove(source)
                destination.shutdown(socket.SHUT_WR)
                if source is upstream:
                    return


class Proxy(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    rbufsize = 0
    timeout = 15

    def log_message(self, *_):
        pass

    def handle_expect_100(self):
        return True  # Forward the origin server's response instead.

    def handle_one_request(self):
        try:
            self.raw_requestline = self.rfile.readline(65537)
            if len(self.raw_requestline) > 65536:
                self.requestline = self.request_version = self.command = ""
                self.send_error(414)
            elif self.raw_requestline and self.parse_request():
                self.forward()
        except OSError:
            pass
        finally:
            self.close_connection = True

    def forward(self):
        tunnel = self.command == "CONNECT"
        try:
            target, host, port = parse_target(self.path, tunnel)
            if (
                self.headers.get_all("Content-Length")
                and self.headers.get("Transfer-Encoding")
                or len(self.headers.get_all("Content-Length", [])) > 1
                or self.headers.defects
            ):
                raise ValueError("Invalid headers")
        except ValueError:
            self.send_error(400, "Invalid proxy request")
            return
        config = self.server.config
        name = host if config.log_hosts else "-"
        started = time.monotonic()
        try:
            upstream = connect_direct(config, host, port)
        except OSError as error:
            logging.warning(
                "failed host=%s port=%d reason=%s", name, port, error.strerror or error
            )
            self.send_error(502, "Connection failed")
            return
        with upstream:
            logging.info(
                "connected %s host=%s port=%d interface=%s setup_ms=%.1f",
                "CONNECT" if tunnel else "HTTP",
                name,
                port,
                config.interface,
                (time.monotonic() - started) * 1000,
            )
            upstream.settimeout(15)
            if tunnel:
                self.send_response_only(200, "Connection Established")
                self.end_headers()
            else:
                self.send_http_headers(upstream, target)
            transfer(self.connection, upstream)

    def send_http_headers(self, upstream, target):
        path = target.path or "/"
        if target.query:
            path += "?" + target.query
        lines = [f"{self.command} {path} HTTP/1.1", f"Host: {target.netloc}"]
        excluded = {
            "host",
            "connection",
            "proxy-connection",
            "proxy-authorization",
            "proxy-authenticate",
            "keep-alive",
        }
        for value in self.headers.get_all("Connection", []):
            excluded.update(item.strip().lower() for item in value.split(","))
        upgrade = self.headers.get("Upgrade")
        if upgrade:
            excluded.discard("upgrade")
        for name, value in self.headers.raw_items():
            if name.lower() not in excluded:
                lines.append(f"{name}: {value}")
        lines.append("Connection: Upgrade" if upgrade else "Connection: close")
        upstream.sendall(("\r\n".join(lines) + "\r\n\r\n").encode("latin-1"))


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = sys.platform != "win32"

    def server_bind(self):
        if sys.platform == "win32":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def __init__(self, config):
        self.config = config
        self.slots = threading.BoundedSemaphore(MAX_CONNECTIONS)
        super().__init__((LOOPBACK, config.port), Proxy)

    def process_request(self, request, address):
        if not self.slots.acquire(blocking=False):
            request.sendall(
                b"HTTP/1.1 503 Busy\r\nConnection: close\r\nContent-Length: 0\r\n\r\n"
            )
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()


def serve(config, log_path=None):
    handlers = (
        [RotatingFileHandler(log_path, maxBytes=1024 * 1024, backupCount=2)]
        if log_path
        else None
    )
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(message)s", handlers=handlers
    )
    with Server(config) as server:
        logging.info(
            "listening http://%s:%d interface=%s",
            LOOPBACK,
            config.port,
            config.interface,
        )
        server.serve_forever()
