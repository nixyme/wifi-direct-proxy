"""Manage the current user's login service without elevated privileges."""

import os
from pathlib import Path
import plistlib
import subprocess
import sys
import time

from network import powershell

LABEL = "io.github.wifidirect.proxy"
HOME = Path.home()
if sys.platform == "win32":
    APP = Path(os.environ["LOCALAPPDATA"]) / "WiFiDirectProxy"
    DEFINITION = None
elif sys.platform == "linux":
    APP = (
        Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
        / "WiFiDirectProxy"
    )
    config = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
    DEFINITION = config / "systemd/user/wifi-direct-proxy.service"
else:
    APP = HOME / "Library/Application Support/WiFiDirectProxy"
    DEFINITION = HOME / "Library/LaunchAgents" / (LABEL + ".plist")

LOG = APP / "proxy.log"
COMMAND = [sys.executable, "-E", "-s", "-B", str(APP / "wifi.py"), "run"]


def execute(*args, check=True):
    return subprocess.run(args, check=check, timeout=20, capture_output=True, text=True)


def launch(*args, check=True):
    return execute("/bin/launchctl", *args, check=check)


def systemctl(*args, check=True):
    return execute("systemctl", "--user", *args, check=check)


def task(script, **values):
    return powershell(
        r"""
        $sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
        $name = "WiFiDirectProxy-$sid"
        $task = Get-ScheduledTask -TaskPath '\' | Where-Object { $_.TaskName -eq $name }
    """
        + script,
        **values,
    )


def snapshot():
    if sys.platform == "win32":
        xml = task(r"if ($task) { Export-ScheduledTask -TaskName $name -TaskPath '\' }")
        return xml or None
    if DEFINITION.is_symlink():
        raise ValueError(f"Refusing to overwrite {DEFINITION}")
    if sys.platform == "linux":
        systemctl("show-environment")
    return DEFINITION.read_bytes() if DEFINITION.exists() else None


def running():
    if sys.platform == "win32":
        return task("if ($task) { $task.State }") == "Running"
    if sys.platform == "linux":
        return (
            systemctl("is-active", "--quiet", DEFINITION.name, check=False).returncode
            == 0
        )
    return launch("print", f"gui/{os.getuid()}/{LABEL}", check=False).returncode == 0


def register(previous=None):
    if sys.platform == "win32":
        if previous:
            task(
                "Register-ScheduledTask -TaskName $name -Xml $env:WDP_XML -Force | Out-Null",
                WDP_XML=previous,
            )
            return
        task(
            """
            $action = New-ScheduledTaskAction -Execute $env:WDP_PYTHON -Argument ('-E -s -B "' + $env:WDP_SCRIPT + '" run')
            $trigger = New-ScheduledTaskTrigger -AtLogOn -User $sid
            $principal = New-ScheduledTaskPrincipal -UserId $sid -LogonType Interactive -RunLevel Limited
            $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
            Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
        """,
            WDP_PYTHON=sys.executable,
            WDP_SCRIPT=str(APP / "wifi.py"),
        )
        return
    DEFINITION.parent.mkdir(parents=True, exist_ok=True)
    if previous:
        DEFINITION.write_bytes(previous)
    elif sys.platform == "linux":

        def quote(value):
            return (
                '"'
                + value.replace("\\", "\\\\")
                .replace('"', '\\"')
                .replace("%", "%%")
                .replace("$", "$$")
                + '"'
            )

        command = " ".join(quote(arg) for arg in COMMAND)
        DEFINITION.write_text(f"""[Unit]
Description=Wi-Fi Direct Proxy

[Service]
ExecStart={command}
Restart=on-failure
RestartSec=10
UMask=0077

[Install]
WantedBy=default.target
""")
    else:
        DEFINITION.write_bytes(
            plistlib.dumps(
                {
                    "Label": LABEL,
                    "ProgramArguments": COMMAND,
                    "WorkingDirectory": str(APP),
                    "RunAtLoad": True,
                    "KeepAlive": True,
                    "ThrottleInterval": 10,
                    "StandardErrorPath": str(APP / "startup.log"),
                    "Umask": 0o077,
                }
            )
        )
    if sys.platform == "linux":
        systemctl("daemon-reload")
        systemctl("enable", DEFINITION.name)


def start():
    if sys.platform == "win32":
        task("Start-ScheduledTask -TaskName $name")
    elif sys.platform == "linux":
        systemctl("start", DEFINITION.name)
    else:
        domain = f"gui/{os.getuid()}"
        launch("enable", f"{domain}/{LABEL}")
        launch("bootstrap", domain, str(DEFINITION))


def stop():
    if sys.platform == "win32":
        task("""
            if ($task -and $task.State -eq 'Running') {
                Stop-ScheduledTask -TaskName $name
                $deadline = [DateTime]::UtcNow.AddSeconds(10)
                while ((Get-ScheduledTask -TaskName $name).State -eq 'Running') {
                    if ([DateTime]::UtcNow -gt $deadline) { throw 'Proxy task did not stop' }
                    Start-Sleep -Milliseconds 150
                }
            }
        """)
    elif sys.platform == "linux":
        if DEFINITION.exists():
            systemctl("stop", DEFINITION.name)
    elif running():
        launch("bootout", f"gui/{os.getuid()}/{LABEL}")
        deadline = time.monotonic() + 5
        while running():
            if time.monotonic() >= deadline:
                raise RuntimeError("LaunchAgent did not unload")
            time.sleep(0.1)


def unregister():
    if sys.platform == "win32":
        task("if ($task) { Unregister-ScheduledTask -TaskName $name -Confirm:$false }")
    elif DEFINITION.exists():
        if sys.platform == "linux":
            systemctl("disable", DEFINITION.name)
        DEFINITION.unlink()
        if sys.platform == "linux":
            systemctl("daemon-reload")
