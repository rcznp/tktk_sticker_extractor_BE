import tempfile
import subprocess

from pathlib import Path

from config import (
    DATA_DIR,
    STICKER_DIRS,
    ADB_PATH
)
from services import adb_client

def adb_find_connect_port(ip):
    port, _result = adb_client.find_connect_port(ip)
    return port

def adb_reset():
    return adb_client.adb_reset_keys()

TRILL_PATH = (
    "/sdcard/Android/data/"
    "com.ss.android.ugc.trill"
)

def is_animated_webp(path):

    try:

        result = subprocess.check_output(
            ["webpinfo", str(path)],
            text=True,
        )

        return "Animation: 1" in result

    except Exception:

        return False
def detect_real_extension(path):

    try:

        result = subprocess.check_output(
            ["file", str(path)],
            text=True,
        )

        result_lower = result.lower()

        if "web/p" in result_lower:

            if is_animated_webp(path):
                return ".awebp"

            return ".webp"

        if "png image" in result_lower:
            return ".png"

        if "gif image" in result_lower:
            return ".gif"

    except Exception:
        pass

    return Path(path).suffix.lower()

def determine_category(
    remote_path,
    real_extension,
    local_temp_path,
):

    remote_lower =remote_path.lower()

    suffix = real_extension.lower()

    # ==================================================
    # ICON / PREVIEW
    # ==================================================

    if (
        "preview" in remote_lower
        or "icon" in remote_lower
    ):

        return "icon_or_preview"

    # ==================================================
    # PNG
    # ==================================================

    if suffix == ".png":

        return "png_asset"

    # ==================================================
    # AWEBP
    # ==================================================

    if suffix == ".awebp":

        return "animated_sticker"

    # ==================================================
    # WEBP CHECK
    # ==================================================

    if suffix == ".webp":

        if is_animated_webp(
            local_temp_path
        ):

            return "animated_sticker"

    # ==================================================
    # DEFAULT
    # ==================================================

    return "static_sticker"

def adb_pair(ip, port, pair_code):
    return adb_client.adb_pair(
        ip,
        port,
        pair_code,
    )

def pull_and_store_file(remote_path,device):

    original_name = Path(remote_path).stem

    temp_filename = Path(remote_path).name

    remote_full_path = (
        f"{TRILL_PATH}/{remote_path}"
    )

    with tempfile.TemporaryDirectory() as tmpdir:

        temp_path = (
            Path(tmpdir) / temp_filename
        )

        pull_result = subprocess.run(
            [
                ADB_PATH,
                "-s",
                device,
                "pull",
                remote_full_path,
                str(temp_path),
            ],
            text=True,
            capture_output=True,
        )

        if pull_result.returncode != 0:

            print(
                f"PULL FAILED: {remote_path}"
            )

            print(
                pull_result.stderr
            )

            return None

        # ==============================================
        # DETECT REAL EXTENSION
        # ==============================================

        real_extension = detect_real_extension(
            temp_path
        )

        filename = (
            original_name + real_extension
        )

        # ==============================================
        # DETERMINE CATEGORY
        # ==============================================

        category = determine_category(
            remote_path,
            real_extension,
            temp_path,
        )

        target_folder = (
            STICKER_DIRS[category]
        )

        target_path = (
            target_folder / filename
        )

        if target_path.exists():

            return None

        target_path.write_bytes(
            temp_path.read_bytes()
        )

        print(f"SAVED: {filename}")
        print(f"→ {category}")

        return {
            "filename": filename,
            "category": category,
            "saved_to": str(target_path),
        }
# ==========================================================
# SCAN RECENT STICKERS
# ==========================================================

def scan_recent_stickers():

    try:

        # ==============================================
        # GET PRIMARY DEVICE
        # ==============================================

        device = get_primary_device()

        if not device:

            return {
                "success": False,
                "stderr": "No adb device connected",
            }

        print("\n==============================")
        print("SCANNING STICKERS")
        print("==============================")
        print("DEVICE:", device)

        # ==============================================
        # FIND RECENT FILES
        # ==============================================

        shell_command = f"""
        cd {TRILL_PATH} &&
        find . -type f -mmin -2
        """

        result = subprocess.run(
            [
                ADB_PATH,
                "-s",
                device,
                "shell",
                shell_command,
            ],
            text=True,
            capture_output=True,
        )

        # ==============================================
        # SHELL FAILED
        # ==============================================

        if result.returncode != 0:

            print("SCAN FAILED")
            print(result.stderr)

            return {
                "success": False,
                "stderr": result.stderr,
            }

        # ==============================================
        # PARSE FILES
        # ==============================================

        files = [
            line.strip()
            for line in result.stdout.splitlines()
            if line.strip()
        ]

        print(f"FOUND {len(files)} FILES")

        imported = []

        # ==============================================
        # IMPORT FILES
        # ==============================================

        for remote_path in files:

            try:

                saved = pull_and_store_file(
                    remote_path,
                    device
                )

                if saved:

                    imported.append(saved)

            except Exception as exc:

                print(
                    f"IMPORT FAILED: "
                    f"{remote_path}"
                )

                print(exc)

        # ==============================================
        # SUCCESS
        # ==============================================

        return {
            "success": True,
            "device": device,
            "count": len(files),
            "new_count": len(imported),
            "imported": imported[:20],
        }

    except Exception as exc:

        print("SCAN EXCEPTION")
        print(exc)

        return {
            "success": False,
            "stderr": str(exc),
        }

# ==========================================================
# CLEAR DATA
# ==========================================================

def clear_data_folders():

    for folder in DATA_DIR.iterdir():

        if not folder.is_dir():
            continue

        for file in folder.iterdir():

            try:
                file.unlink()

            except Exception:
                pass
def adb_connect(ip, port):
    return adb_client.adb_connect(
        ip,
        port,
    )
    
# ==========================================================
# ADB DEVICES
# ==========================================================

def adb_devices():
    return adb_client.adb_devices()
    
def get_primary_device():
    result = adb_client.adb_devices()
    devices = adb_client.parse_connected_devices(
        result.get("stdout", "")
    )

    if devices:
        return devices[0]

    return None
