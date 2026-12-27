"""Interface selection and socket binding for the supported operating systems."""

import base64
import os
from pathlib import Path
import re
import socket
import struct
import subprocess
import sys


def powershell(script, **values):
    executable = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    source = (
        "[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false); $ErrorActionPreference = 'Stop'; "
        + script
        + "\nexit 0"
    )
    encoded = base64.b64encode(source.encode("utf-16-le")).decode("ascii")
    result = subprocess.run(
        [
            str(executable),
            "-NoProfile",
            "-NonInteractive",
            "-EncodedCommand",
            encoded,
        ],
        env={**os.environ, **values},
        timeout=20,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode:
        raise RuntimeError(
            result.stderr.strip() or f"PowerShell failed ({result.returncode})"
        )
    return result.stdout.strip()


def wifi_interface():
    if sys.platform == "darwin":
        output = subprocess.check_output(
            ["/usr/sbin/networksetup", "-listallhardwareports"], text=True, timeout=5
        )
        match = re.search(
            r"^Hardware Port: (?:Wi-Fi|AirPort)\nDevice: (\w+)", output, re.M
        )
        if match:
            return match.group(1)
    elif sys.platform == "win32":
        indexes = powershell("""
            Get-NetAdapter -Physical | Where-Object {
                $_.Status -eq 'Up' -and $_.NdisPhysicalMedium -in 1,9
            } | ForEach-Object { $_.ifIndex }
        """).splitlines()
        if len(indexes) == 1:
            return indexes[0]
        if indexes:
            raise ValueError(
                "Multiple Wi-Fi adapters. Specify --interface with an ifIndex."
            )
    elif sys.platform == "linux":
        devices = [
            device
            for device in Path("/sys/class/net").iterdir()
            if (device / "wireless").exists() or (device / "phy80211").exists()
        ]
        if len(devices) == 1:
            return devices[0].name
        active = [
            device.name
            for device in devices
            if (device / "operstate").read_text().strip() == "up"
        ]
        if len(active) == 1:
            return active[0]
    raise ValueError(
        "Cannot select Wi-Fi automatically. Specify --interface or WIFI_INTERFACE."
    )


def interface_index(interface):
    if sys.platform == "win32":
        if (
            not interface.isascii()
            or not interface.isdigit()
            or not 0 < int(interface) < 2**32
        ):
            raise ValueError("Windows requires the numeric adapter ifIndex.")
        index = int(interface)
        socket.if_indextoname(index)
        return index
    return socket.if_nametoindex(interface)


def bind_interface(sock, interface):
    """Fail closed if the operating system rejects the interface binding."""
    index = interface_index(interface)
    ipv6 = sock.family == socket.AF_INET6
    level = socket.IPPROTO_IPV6 if ipv6 else socket.IPPROTO_IP
    if sys.platform == "darwin":
        sock.setsockopt(level, 125 if ipv6 else 25, index)
    elif sys.platform == "win32":
        # Winsock expects IPv4 IP_UNICAST_IF in network byte order and IPv6 in host order.
        sock.setsockopt(level, 31, struct.pack("=I" if ipv6 else "!I", index))
    elif sys.platform == "linux":
        sock.setsockopt(
            socket.SOL_SOCKET, socket.SO_BINDTODEVICE, os.fsencode(interface) + b"\0"
        )
    else:
        raise OSError("Unsupported operating system")
