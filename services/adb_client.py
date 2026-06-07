import os
import re
import shutil
import subprocess
from pathlib import Path

from config import ADB_PATH


DEFAULT_TIMEOUT = 15
CONNECT_SERVICE = "_adb-tls-connect._tcp"


def resolve_adb_path():
    env_path = os.getenv("ADB_PATH")

    if env_path:
        return env_path

    if ADB_PATH:
        return ADB_PATH

    return shutil.which("adb") or "adb"


def run_adb(args, timeout=DEFAULT_TIMEOUT):
    adb_path = resolve_adb_path()
    command = [adb_path, *args]

    try:
        result = subprocess.run(
            command,
            text=True,
            capture_output=True,
            timeout=timeout,
        )

        return {
            "success": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": command,
        }

    except FileNotFoundError:
        return {
            "success": False,
            "returncode": None,
            "stdout": "",
            "stderr": f"adb not found at {adb_path}",
            "command": command,
        }

    except subprocess.TimeoutExpired as exc:
        return {
            "success": False,
            "returncode": None,
            "stdout": exc.stdout or "",
            "stderr": f"adb command timed out after {timeout}s",
            "command": command,
        }

    except Exception as exc:
        return {
            "success": False,
            "returncode": None,
            "stdout": "",
            "stderr": str(exc),
            "command": command,
        }


def adb_version():
    return run_adb(["version"])


def adb_devices(long=False):
    args = ["devices"]

    if long:
        args.append("-l")

    return run_adb(args, timeout=10)


def parse_connected_devices(devices_stdout):
    devices = []

    for line in devices_stdout.splitlines():
        line = line.strip()

        if not line or line.startswith("List of devices"):
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        if parts[1] == "device":
            devices.append(parts[0])

    return devices


def adb_mdns_services():
    return run_adb(["mdns", "services"], timeout=10)


def find_connect_port(ip):
    result = adb_mdns_services()

    if not result["success"]:
        return None, result

    for line in result["stdout"].splitlines():
        if ip not in line or CONNECT_SERVICE not in line:
            continue

        match = re.search(r":(\d+)\b", line)

        if match:
            return match.group(1), result

    return None, result


def adb_pair(ip, port, pair_code):
    target = f"{ip}:{port}"

    result = run_adb(
        ["pair", target, pair_code],
        timeout=DEFAULT_TIMEOUT,
    )

    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")

    result["paired"] = (
        result["success"]
        and "Successfully paired" in f"{stdout}\n{stderr}"
    )

    return result


def adb_connect(ip, port=None):
    mdns_result = None

    if not port:
        port, mdns_result = find_connect_port(ip)

        if not port:
            return {
                "success": False,
                "connected": False,
                "stdout": "",
                "stderr": "Missing connect port and no wireless ADB connect service was discovered for this IP.",
                "devices_output": "",
                "mdns_output": mdns_result.get("stdout", "") if mdns_result else "",
                "mdns_error": mdns_result.get("stderr", "") if mdns_result else "",
            }

    target = f"{ip}:{port}"
    connect_result = run_adb(["connect", target])
    devices_result = adb_devices()
    connected_devices = parse_connected_devices(devices_result.get("stdout", ""))
    actual_connected = target in connected_devices

    output = f"{connect_result.get('stdout', '')}\n{connect_result.get('stderr', '')}"

    if not actual_connected and "already connected" in output.lower():
        actual_connected = True

    return {
        "success": actual_connected,
        "connected": actual_connected,
        "target": target,
        "ip": ip,
        "port": port,
        "stdout": connect_result.get("stdout", ""),
        "stderr": connect_result.get("stderr", ""),
        "returncode": connect_result.get("returncode"),
        "devices_output": devices_result.get("stdout", ""),
        "devices_stderr": devices_result.get("stderr", ""),
        "mdns_output": mdns_result.get("stdout", "") if mdns_result else "",
    }


def adb_reset_keys():
    kill_result = run_adb(["kill-server"], timeout=10)
    android_dir = Path.home() / ".android"
    removed = []
    errors = []

    for key_file in android_dir.glob("adbkey*"):
        try:
            key_file.unlink()
            removed.append(str(key_file))
        except Exception as exc:
            errors.append(f"{key_file}: {exc}")

    return {
        "success": not errors,
        "kill_server": kill_result,
        "removed": removed,
        "errors": errors,
    }
