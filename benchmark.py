"""Compare the existing route with the local proxy using alternating requests."""

import argparse
import os
import statistics
import subprocess
import sys


def measure(url, proxy):
    command = [
        "curl.exe" if sys.platform == "win32" else "curl",
        "-q",
        "--http1.1",
        "--max-time",
        "10",
        "--silent",
        "--show-error",
        "--output",
        os.devnull,
        "--write-out",
        "%{http_code} %{time_total}",
    ]
    if proxy:
        command.extend(["--proxy", proxy, "--noproxy", ""])
    result = subprocess.run([*command, url], capture_output=True, text=True, timeout=12)
    code, duration = result.stdout.split()
    return code, float(duration) * 1000, result.returncode == 0 and code.startswith("2")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url", nargs="?", default="https://www.baidu.com/")
    parser.add_argument("--port", type=int, default=18763)
    parser.add_argument("--rounds", type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.rounds <= 50:
        parser.error("Use 1–50 rounds")
    samples = {"Default": [], "Wi-Fi": []}
    routes = {"Default": None, "Wi-Fi": f"http://127.0.0.1:{args.port}"}
    for index in range(args.rounds):
        for route in list(routes)[:: 1 if index % 2 == 0 else -1]:
            code, ms, ok = measure(args.url, routes[route])
            print(
                f"{index + 1:02} {route:7} HTTP {code} {ms:7.1f} ms {'OK' if ok else 'FAIL'}",
                flush=True,
            )
            if ok:
                samples[route].append(ms)
    for route, times in samples.items():
        median = f"{statistics.median(times):.1f} ms" if times else "n/a"
        print(f"{route}: {len(times)}/{args.rounds} successful, median {median}")


if __name__ == "__main__":
    main()
