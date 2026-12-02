# Android TV logs MCP

A small MCP server that lets KAVIA read logs from an Android TV device or emulator through `adb`. Tokens, API keys, passwords and IP addresses are redacted before logs are returned.

## Tools

| Tool | What it does |
|---|---|
| `list_devices` | Lists connected Android TVs and emulators (`adb devices`). |
| `read_logcat` | Returns recent logcat lines. Parameters: `lines` (1–2000, default 300), `package` (e.g. `org.jellyfin.androidtv.debug`; filters to that app's process), `min_level` (`V D I W E F`, default `W`), `serial`. |
| `read_crash_log` | Returns recent stack traces from the `crash` log buffer. Parameters: `lines` (up to 1000, default 200), `serial`. |

## Requirements

- Python 3.12
- Android SDK platform-tools (`adb`)
- A running Android TV emulator or a connected device

## Setup

```bash
git clone git@github.com:wajid-kavia/android-tv-mcp.git ~/kavia-tv-mcp
cd ~/kavia-tv-mcp
python3 -m venv venv
venv/bin/pip install "mcp==2.3.0"
```

Check that adb can see your device:

```bash
~/Android/Sdk/platform-tools/adb devices
```

## Configuration

Two optional environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `ADB` | `~/Android/Sdk/platform-tools/adb` | Path to the adb binary. |
| `TV_SERIAL` | `emulator-5554` | Device used when a tool call doesn't pass `serial`. |

## Adding it to KAVIA

In KAVIA's settings, add a **Local MCP server** with these values (replace `/home/hp/kavia-tv-mcp` with where you cloned the repo):

| Field | Value |
|---|---|
| Name | `Android TV logs` |
| Transport | `stdio` |
| Command | `/home/hp/kavia-tv-mcp/venv/bin/python` |
| Arguments (one per line) | `/home/hp/kavia-tv-mcp/server.py` |
| Working directory | `/home/hp/kavia-tv-mcp` |

Use absolute paths. The command must be the venv's Python so the `mcp` package is found.

## Running it by hand

```bash
venv/bin/python server.py
```

The server speaks MCP over stdio, so it waits for a client on stdin. Stop it with Ctrl+C.
