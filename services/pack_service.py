from pathlib import Path
import hashlib
import re
from postgres_db.db import db

from postgres_db.models import (
    StickerPack,
    StickerAsset,
    PackSticker
)

from services.s3_service import (
    upload_sticker
)
from services.image_processing_service import (
    process_static_sticker,
    process_animated_sticker,
    generate_tray_icon
)

from config import STICKER_DIRS

from services.image_service import (
    is_animated_webp
)

# ==========================================================
# GENERATE IDENTIFIER
# ==========================================================

def generate_identifier(name):

    value = name.lower()

    value = re.sub(
        r"[^a-z0-9]+",
        "_",
        value
    )

    value = value.strip("_")

    return value
# ==========================================================
# CREATE PACK
# ==========================================================

def create_pack(
    pack_name,
    author=None,
    tray_icon=None
):

    identifier = generate_identifier(
    pack_name
    )

    pack = StickerPack(
        identifier=identifier,
        pack_name=pack_name,
        author=author,
        tray_icon=tray_icon
    )

    db.session.add(pack)

    db.session.commit()

    return {
        "success": True,
        "pack_id": pack.id,
        "pack_name": pack.pack_name
    }


# ==========================================================
# HASH FILE
# ==========================================================

def hash_file(path):

    sha256 = hashlib.sha256()

    with open(path, "rb") as f:

        while True:

            chunk = f.read(8192)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


# ==========================================================
# ADD STICKER TO PACK
# ==========================================================

def add_sticker_to_pack(
    pack_id,
    sticker_path,
    emoji=None
):

    # --------------------------------------
    # Find pack
    # --------------------------------------

    pack = StickerPack.query.get(pack_id)

    if not pack:
        raise Exception("Pack not found")

    # --------------------------------------
    # Resolve local file
    # --------------------------------------

    category, filename = sticker_path.split("/", 1)

    local_path = STICKER_DIRS[category] / filename

    if not local_path.exists():
        raise FileNotFoundError("Sticker not found")

    # --------------------------------------
    # Hash sticker
    # --------------------------------------

    sticker_hash = hash_file(local_path)

    # --------------------------------------
    # Check existing asset
    # --------------------------------------

    existing_asset = StickerAsset.query.filter_by(
        hash=sticker_hash
    ).first()

    # --------------------------------------
    # Create asset if missing
    # --------------------------------------

    if existing_asset:

        asset = existing_asset

    else:

        s3_key = f"stickers/{sticker_hash}.webp"

        # --------------------------------------
        # Process sticker first
        # --------------------------------------

        animated = is_animated_webp(local_path)

        if animated:

            processed_path = process_animated_sticker(
                local_path
            )

        else:

            processed_path = process_static_sticker(
                local_path
            )

        # --------------------------------------
        # Generate tray icon
        # --------------------------------------

        tray_path = generate_tray_icon(
            processed_path
        )

        # --------------------------------------
        # Upload processed sticker
        # --------------------------------------

        s3_key = f"stickers/{sticker_hash}.webp"

        upload_sticker(
            s3_key=s3_key,
            local_path=str(processed_path)
        )

        # --------------------------------------
        # Upload tray icon
        # One tray per pack
        # --------------------------------------

        tray_key = (
            f"packs/{pack.identifier}/tray.webp"
        )

        upload_sticker(
            s3_key=tray_key,
            local_path=str(tray_path)
        )

        # --------------------------------------
        # Save tray to pack
        # --------------------------------------

        pack.tray_icon = tray_key

        # --------------------------------------
        # Create DB asset
        # --------------------------------------

        asset = StickerAsset(
            hash=sticker_hash,
            s3_key=s3_key,
            mime_type="image/webp",
            is_animated=animated
        )

        db.session.add(asset)

        db.session.commit()

    # --------------------------------------
    # Prevent duplicate mapping
    # --------------------------------------

    existing_mapping = PackSticker.query.filter_by(
        pack_id=pack.id,
        sticker_asset_id=asset.id
    ).first()

    if existing_mapping:

        return {
            "success": True,
            "message": "Sticker already in pack",
            "pack_id": pack.id
        }

    # --------------------------------------
    # Determine next position
    # --------------------------------------

    sticker_count = PackSticker.query.filter_by(
        pack_id=pack.id
    ).count()

    # --------------------------------------
    # Create mapping
    # --------------------------------------

    mapping = PackSticker(
        pack_id=pack.id,
        sticker_asset_id=asset.id,
        emoji=emoji,
        position=sticker_count
    )

    db.session.add(mapping)

    db.session.commit()

    return {
        "success": True,
        "pack_id": pack.id,
        "sticker": {
            "asset_id": asset.id,
            "hash": asset.hash,
            "s3_key": asset.s3_key,
            "emoji": emoji,
            "is_animated": asset.is_animated
        }
    }

# ==========================================================
# REMOVE STICKER FROM PACK
# ==========================================================

def remove_sticker_from_pack(
    pack_id,
    sticker_hash,
):

    # --------------------------------------
    # Find pack
    # --------------------------------------

    pack = StickerPack.query.get(pack_id)

    if not pack:
        raise Exception("Pack not found")

    # --------------------------------------
    # Find sticker asset by hash
    # --------------------------------------

    asset = StickerAsset.query.filter_by(
        hash=sticker_hash
    ).first()

    if not asset:

        return {
            "success": True,
            "message": "Sticker asset not found, nothing to remove",
            "pack_id": pack.id,
        }

    # --------------------------------------
    # Find mapping only
    # --------------------------------------

    mapping = PackSticker.query.filter_by(
        pack_id=pack.id,
        sticker_asset_id=asset.id
    ).first()

    if not mapping:

        return {
            "success": True,
            "message": "Sticker not in pack",
            "pack_id": pack.id,
        }

    # --------------------------------------
    # Delete mapping only
    # Do NOT delete StickerAsset
    # Do NOT delete S3 object
    # --------------------------------------

    db.session.delete(mapping)
    db.session.commit()

    return {
        "success": True,
        "message": "Sticker removed from pack",
        "pack_id": pack.id,
        "asset_id": asset.id,
        "hash": asset.hash,
    }
