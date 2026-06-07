from pathlib import Path

from config import (
    DATA_DIR,
    STICKER_DIRS,
)


# ==========================================================
# SAFE PATH RESOLUTION
# ==========================================================

def safe_data_path(relative_path: str):

    """
    Prevent path traversal attacks.

    Example:
        animated_sticker/test.webp

    Prevents:
        ../../etc/passwd
    """

    full_path = (DATA_DIR / relative_path).resolve()

    if DATA_DIR.resolve() not in full_path.parents:
        return None

    return full_path


# ==========================================================
# STICKER CATEGORY HELPERS
# ==========================================================

def get_sticker_folder(category: str):

    """
    Return folder Path object from category name.
    """

    return STICKER_DIRS.get(category)


def get_all_sticker_folders():

    """
    Return all sticker folders.
    """

    return list(STICKER_DIRS.values())


# ==========================================================
# FILE HELPERS
# ==========================================================

def file_exists(path: Path):

    return path.exists() and path.is_file()


def ensure_directory(path: Path):

    path.mkdir(
        parents=True,
        exist_ok=True,
    )


# ==========================================================
# INITIAL SETUP
# ==========================================================

def ensure_project_folders():

    """
    Create required folders if missing.
    """

    ensure_directory(DATA_DIR)

    for folder in STICKER_DIRS.values():
        ensure_directory(folder)