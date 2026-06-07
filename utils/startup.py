import shutil
from pathlib import Path

from config import (
    BASE_DIR,
    DATA_DIR,
    STATIC_DIR,
    TEMPLATE_DIR,
    STICKER_DIRS,
)

from utils.paths import ensure_project_folders


# ==========================================================
# DEPENDENCY CHECKS
# ==========================================================

def check_webpinfo():

    """
    Check if webpinfo exists on system.
    """

    return shutil.which("webpinfo") is not None


def check_ffmpeg():

    """
    Check if ffmpeg exists on system.
    """

    return shutil.which("ffmpeg") is not None


# ==========================================================
# FOLDER STATUS
# ==========================================================

def print_folder_status():

    print("\nSticker folders:")

    for name, folder in STICKER_DIRS.items():

        count = 0

        if folder.exists():
            count = len(list(folder.iterdir()))

        print(f"  [{name}]")
        print(f"      path: {folder}")
        print(f"      files: {count}")


# ==========================================================
# ENVIRONMENT STATUS
# ==========================================================

def print_environment_status():

    print("\nEnvironment checks:")

    print(
        f"  webpinfo: "
        f"{'OK' if check_webpinfo() else 'MISSING'}"
    )

    print(
        f"  ffmpeg: "
        f"{'OK' if check_ffmpeg() else 'MISSING'}"
    )


# ==========================================================
# PROJECT INFO
# ==========================================================

def print_project_info():

    print("=" * 60)
    print("TikTok Sticker Backend")
    print("=" * 60)

    print(f"Base dir:      {BASE_DIR}")
    print(f"Data dir:      {DATA_DIR}")
    print(f"Static dir:    {STATIC_DIR}")
    print(f"Templates dir: {TEMPLATE_DIR}")


# ==========================================================
# URLS
# ==========================================================

def print_urls():

    print("\nServer URLs:")

    print("  Home:")
    print("      http://127.0.0.1:5050")

    print("\n  API:")
    print("      http://127.0.0.1:5050/api/stickers")

    print("\n  Health:")
    print("      http://127.0.0.1:5050/api/health")


# ==========================================================
# STARTUP ENTRYPOINT
# ==========================================================

def print_startup_message():

    ensure_project_folders()

    print_project_info()

    print_environment_status()

    print_folder_status()

    print_urls()

    print("\nReady.")
    print("=" * 60)