from postgres_db.models import (
    StickerPack,
    PackSticker
)

from services.s3_service import (
    build_s3_url
)

import time
# ==========================================================
# GET ALL PACKS
# ==========================================================

def get_all_packs():

    packs = StickerPack.query.all()

    results = []

    for pack in packs:

        stickers = []

        sorted_mappings = sorted(
            pack.stickers,
            key=lambda x: x.position or 0
        )

        for mapping in sorted_mappings:

            asset = mapping.sticker_asset

            stickers.append({
                "mapping_id": mapping.id,
                "asset_id": asset.id,
                "hash": asset.hash,
                "url": build_s3_url(asset.s3_key),
                "s3_key": asset.s3_key,
                "is_animated": asset.is_animated,
                "emoji": mapping.emoji,
                "position": mapping.position
            })

        results.append({
            "id": pack.id,
            "name": pack.pack_name,
            "author": pack.author,
            "tray_icon": pack.tray_icon,
            "stickers": stickers,
            "created_at": str(pack.created_at)
        })

    return results

def get_android_packs():

    packs = StickerPack.query.all()

    result = {
        "android_play_store_link": "",
        "ios_app_store_link": "",
        "sticker_packs": []
    }

    for pack in packs:

        stickers = []

        sorted_mappings = sorted(
            pack.stickers,
            key=lambda x: x.position or 0
        )

        for mapping in sorted_mappings:

            asset = mapping.sticker_asset

            filename = f"{asset.hash}.webp"

            stickers.append({
                "image_file": filename,
                "emojis": [mapping.emoji or "😀"],

                # Android sync helper
                "download_url": build_s3_url(asset.s3_key)
            })

        result["sticker_packs"].append({

            "identifier":
                f"{pack.identifier}_{int(time.time())}",

            "image_data_version":
                str(int(time.time())),

            "name": pack.pack_name,

            "publisher": pack.author or "RCZ",

            "tray_image_file": "tray.webp",


            "tray_download_url":
                build_s3_url(pack.tray_icon),

            "image_data_version": "1",

            "avoid_cache": False,

            "animated_sticker_pack": True,

            "publisher_email": "",
            "publisher_website": "",
            "privacy_policy_website": "",
            "license_agreement_website": "",

            "stickers": stickers
        })

    return result