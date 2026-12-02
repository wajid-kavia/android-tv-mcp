import os, re, subprocess
from mcp.server.mcpserver import MCPServer

ADB = os.environ.get("ADB", os.path.expanduser("~/Android/Sdk/platform-tools/adb"))
DEFAULT_SERIAL = os.environ.get("TV_SERIAL", "emulator-5554")
mcp = MCPServer("android-tv-logs")


def adb(serial, *args, timeout=20):
    r = subprocess.run([ADB, "-s", serial or DEFAULT_SERIAL, *args],
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout + r.stderr


def redact(text):
    text = re.sub(r"(?i)(authorization|token|api[_-]?key|password)\S*[=: ]+\S+",
                  r"\1=<redacted>", text)
    return re.sub(r"\b\d{1,3}(\.\d{1,3}){3}\b", "<ip>", text)


@mcp.tool()
def list_devices() -> str:
    """List connected Android TVs / emulators."""
    return subprocess.run([ADB, "devices"], capture_output=True, text=True).stdout


@mcp.tool()
def read_logcat(lines: int = 300, package: str = "", min_level: str = "W", serial: str = "") -> str:
    """Recent logs. package: e.g. org.jellyfin.androidtv.debug. min_level: V D I W E F."""
    lines = max(1, min(lines, 2000))
    args = ["logcat", "-d", "-t", str(lines), f"*:{min_level[:1].upper()}"]
    if package:
        pid = adb(serial, "shell", "pidof", package).strip().split()
        if not pid:
            return f"{package} is not running."
        args.insert(1, f"--pid={pid[0]}")
    return redact(adb(serial, *args))


@mcp.tool()
def read_crash_log(lines: int = 200, serial: str = "") -> str:
    """Recent crashes (the 'crash' log buffer: stack traces)."""
    return redact(adb(serial, "logcat", "-b", "crash", "-d", "-t", str(min(lines, 1000))))


if __name__ == "__main__":
    mcp.run(transport="stdio")
