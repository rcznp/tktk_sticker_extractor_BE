from flask import (
    Blueprint,
    jsonify,
    render_template,
    request,
    send_file,
)

from services.sticker_service import collect_stickers

from services.image_service import (
    convert_to_whatsapp_webp
)

from services.pack_service import (
    create_pack,
    add_sticker_to_pack,
    remove_sticker_from_pack,
)

from services.db_service import (
    get_all_packs
)

from utils.paths import safe_data_path


stickers_bp = Blueprint("stickers", __name__)


# ==========================================================
# HOME
# ==========================================================

@stickers_bp.route("/")
def index():
    return render_template("index.html")


# ==========================================================
# STICKER LISTING
# ==========================================================

@stickers_bp.route("/api/stickers")
def get_stickers():
    return jsonify(collect_stickers())


# ==========================================================
# SERVE LOCAL FILES
# ==========================================================

@stickers_bp.route("/serve/<path:filepath>")
def serve_file(filepath):

    full_path = safe_data_path(filepath)

    if full_path is None or not full_path.exists():

        return jsonify({
            "error": "file not found"
        }), 404

    return send_file(full_path)


# ==========================================================
# CONVERT ROUTE
# ==========================================================

@stickers_bp.route("/convert")
def convert_sticker():

    image_path = request.args.get("path")

    if not image_path:

        return jsonify({
            "error": "missing path"
        }), 400

    full_path = safe_data_path(image_path)

    if full_path is None or not full_path.exists():

        return jsonify({
            "error": f"file not found: {image_path}"
        }), 404

    try:

        return convert_to_whatsapp_webp(full_path)

    except Exception as exc:

        print(exc)

        return jsonify({
            "error": str(exc)
        }), 500


# ==========================================================
# CREATE PACK
# ==========================================================

@stickers_bp.route(
    "/api/packs/create",
    methods=["POST"]
)
def api_create_pack():

    data = request.json

    pack_name = data.get("pack_name")
    author = data.get("author")
    tray_icon = data.get("tray_icon")

    if not pack_name:

        return jsonify({
            "success": False,
            "error": "pack_name required"
        }), 400

    result = create_pack(
        pack_name=pack_name,
        author=author,
        tray_icon=tray_icon
    )

    return jsonify(result)


# ==========================================================
# GET ALL PACKS
# ==========================================================

@stickers_bp.route(
    "/api/packs",
    methods=["GET"]
)
def get_packs_route():

    packs = get_all_packs()

    return jsonify({
        "success": True,
        "packs": packs
    })

# ==========================================================
# ADD STICKER TO PACK
# ==========================================================

@stickers_bp.route(
    "/api/packs/add-sticker",
    methods=["POST"]
)
def api_add_sticker():

    data = request.json

    pack_id = data.get("pack_id")
    sticker_path = data.get("sticker_path")
    emoji = data.get("emoji")

    if not pack_id or not sticker_path:

        return jsonify({
            "success": False,
            "error": "pack_id and sticker_path required"
        }), 400

    try:

        result = add_sticker_to_pack(
            pack_id,
            sticker_path,
            emoji
        )

        return jsonify(result)

    except Exception as exc:

        print(exc)

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500
    
# ==========================================================
# REMOVE STICKER FROM PACK
# ==========================================================

@stickers_bp.route(
    "/api/packs/remove-sticker",
    methods=["POST"]
)
def api_remove_sticker():

    data = request.json

    pack_id = data.get("pack_id")
    sticker_hash = data.get("sticker_hash")

    if not pack_id or not sticker_hash:

        return jsonify({
            "success": False,
            "error": "pack_id and sticker_hash required"
        }), 400

    try:

        result = remove_sticker_from_pack(
            pack_id,
            sticker_hash
        )

        return jsonify(result)

    except Exception as exc:

        print(exc)

        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500