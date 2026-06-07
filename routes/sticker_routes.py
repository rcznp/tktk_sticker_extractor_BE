#for talking to android APP
from flask import (
    Blueprint,
    jsonify
)

from services.db_service import (
    get_android_packs,
    get_all_packs
)

sticker_bp = Blueprint(
    "android_stickers",
    __name__
)

# ==========================================================
# INTERNAL ADMIN VIEW
# ==========================================================

@sticker_bp.route("/api/packs")
def packs():

    return jsonify(
        get_all_packs()
    )


# ==========================================================
# ANDROID EXPORT FORMAT
# ==========================================================

@sticker_bp.route("/api/android/packs")
def android_packs():

    return jsonify(
        get_android_packs()
    )