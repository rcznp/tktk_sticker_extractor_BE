from flask import Blueprint, jsonify

from postgres_db.models import StickerPack

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health")
def health():

    return jsonify({
        "status": "ok",
    })
@health_bp.route("/test-db")
def test_db():

    packs = StickerPack.query.all()

    return {
        "count": len(packs)
    }