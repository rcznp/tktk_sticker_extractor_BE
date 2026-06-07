import hashlib

from config import STICKER_DIRS, MEDIA_EXTS

from services.image_service import (
    is_whatsapp_compatible,
    is_animated_webp,
)


def calculate_file_hash(path):

    hasher = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(lambda: file.read(8192), b""):
            hasher.update(chunk)

    return hasher.hexdigest()


def collect_stickers():

    files = []

    for category, folder in STICKER_DIRS.items():

        if not folder.exists():
            continue

        for path in sorted(folder.iterdir()):

            if path.suffix.lower() not in MEDIA_EXTS:
                continue

            files.append({
                "path": f"{category}/{path.name}",
                "type": category,
                "name": path.name,
                "size_kb": round(path.stat().st_size / 1024, 1),
                "is_compatible": is_whatsapp_compatible(path),
                "is_animated": is_animated_webp(path),

                # important: same identity as DB sticker asset
                "hash": calculate_file_hash(path),
            })

    return files