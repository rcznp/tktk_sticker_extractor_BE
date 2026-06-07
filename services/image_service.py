import io
import subprocess

from flask import send_file
from PIL import Image


# ==========================================================
# WEBP DETECTION
# ==========================================================

def is_animated_webp(path):

    try:

        result = subprocess.check_output(
            ["webpinfo", str(path)],
            text=True,
        )

        return "Animation: 1" in result

    except Exception:
        return False


# ==========================================================
# WHATSAPP CHECK
# ==========================================================

def is_whatsapp_compatible(path):

    try:

        with Image.open(path) as img:

            return (
                img.size == (512, 512)
                and img.mode == "RGBA"
            )

    except Exception:
        return False


# ==========================================================
# CONVERSION
# ==========================================================

def convert_to_whatsapp_webp(full_path):

    # ======================================================
    # ANIMATED
    # ======================================================

    if is_animated_webp(full_path):

        print(f"[ANIMATED] {full_path.name}")

        return send_file(
            full_path,
            mimetype="image/webp",
            as_attachment=True,
            download_name=full_path.name,
        )

    # ======================================================
    # STATIC
    # ======================================================

    with Image.open(full_path) as img:

        new_img = Image.new(
            "RGBA",
            (512, 512),
            (0, 0, 0, 0),
        )

        scale = min(
            512 / img.width,
            512 / img.height,
        )

        new_width = int(img.width * scale)
        new_height = int(img.height * scale)

        if img.mode != "RGBA":
            img = img.convert("RGBA")

        img_resized = img.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS,
        )

        x = (512 - new_width) // 2
        y = (512 - new_height) // 2

        new_img.paste(
            img_resized,
            (x, y),
            img_resized,
        )

        img_io = io.BytesIO()

        new_img.save(
            img_io,
            "WEBP",
            quality=85,
            lossless=False,
        )

        img_io.seek(0)

        return send_file(
            img_io,
            mimetype="image/webp",
            as_attachment=True,
            download_name=f"{full_path.stem}_whatsapp.webp",
        )