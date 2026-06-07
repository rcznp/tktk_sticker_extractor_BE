from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

STATIC_DIR = BASE_DIR / "static"

TEMPLATE_DIR = BASE_DIR / "templates"
ADB_PATH = "/opt/homebrew/bin/adb"


STICKER_DIRS = {
    "animated_sticker": DATA_DIR / "animated_sticker",
    "static_sticker": DATA_DIR / "static_sticker",
    "png_asset": DATA_DIR / "png_asset",
    "icon_or_preview": DATA_DIR / "icon_or_preview",
}

MEDIA_EXTS = {
    ".awebp",
    ".webp",
    ".png",
    ".gif",
    ".jpg",
    ".jpeg",
}