"""Regression tests for local proxy behavior. No internet access required."""

import socket
import sys
import threading
import unittest
from dataclasses import replace
from unittest.mock import patch

import relay


class ProxyTests(unittest.TestCase):
    def setUp(self):
        interface = {"darwin": "lo0", "win32": "1", "linux": "lo"}[sys.platform]
        config = relay.Config(interface, 0, "dns.alidns.com", "223.5.5.5", False)
        self.server = relay.Server(config)
        self.port = self.server.server_port
        self.server.config = replace(config, port=self.port)
        worker = threading.Thread(target=self.server.serve_forever, args=(0.01,))
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self, data):
        client = socket.create_connection(("127.0.0.1", self.port), timeout=2)
        self.addCleanup(client.close)
        client.sendall(data)
        return client

    def test_prevent_loop(self):
        for name in ("127.0.0.1", "[::ffff:127.0.0.1]"):
            client = self.request(
                f"CONNECT {name}:{self.port} HTTP/1.1\r\n\r\n".encode()
            )
            self.assertIn(b"502", client.recv(1024))

    def test_invalid_target(self):
        for target in ("example.org", "host:0", "user@host:443", "host:443/path"):
            client = self.request(f"CONNECT {target} HTTP/1.1\r\n\r\n".encode())
            self.assertIn(b"400", client.recv(1024))

    def test_http_post(self):
        with socket.socket() as origin:
            origin.bind(("127.0.0.1", 0))
            origin.listen()
            origin.settimeout(2)
            port = origin.getsockname()[1]
            client = self.request(
                f"POST http://127.0.0.1:{port}/a?b=1 HTTP/1.1\r\n".encode()
                + b"Host: wrong\r\nProxy-Authorization: private\r\nContent-Length: 4\r\n\r\ndata"
            )
            upstream, _ = origin.accept()
            with upstream:
                upstream.settimeout(2)
                data = b""
                while not data.endswith(b"\r\n\r\ndata"):
                    chunk = upstream.recv(1024)
                    self.assertTrue(chunk)
                    data += chunk
                self.assertIn(b"POST /a?b=1 HTTP/1.1", data)
                self.assertIn(f"Host: 127.0.0.1:{port}".encode(), data)
                self.assertNotIn(b"private", data)
                upstream.sendall(b"HTTP/1.1 204 No Content\r\n\r\n")
            self.assertIn(b"204", client.recv(1024))

    def test_tunnel(self):
        with socket.socket() as origin:
            origin.bind(("127.0.0.1", 0))
            origin.listen()
            origin.settimeout(2)
            port = origin.getsockname()[1]
            client = self.request(f"CONNECT 127.0.0.1:{port} HTTP/1.1\r\n\r\n".encode())
            upstream, _ = origin.accept()
            with upstream:
                upstream.settimeout(2)
                self.assertIn(b"200", client.recv(1024))
                client.sendall(b"ping")
                self.assertEqual(upstream.recv(4), b"ping")
                upstream.sendall(b"pong")
                self.assertEqual(client.recv(4), b"pong")

    def test_timeout_falls_back_to_ipv6(self):
        relay.lookup.cache_clear()
        with patch(
            "relay.dns_request",
            side_effect=[
                TimeoutError(),
                b'{"Answer":[{"type":28,"data":"2001:db8::1"}]}',
            ],
        ):
            result = list(relay.addresses_for(self.server.config, "example.org"))
            self.assertEqual(str(result[0]), "2001:db8::1")


if __name__ == "__main__":
    unittest.main()
