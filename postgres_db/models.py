from postgres_db.db import db
from datetime import datetime


# ==========================================================
# STICKER PACK
# ==========================================================

class StickerPack(db.Model):

    __tablename__ = "sticker_packs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # WhatsApp / Android stable identifier
    identifier = db.Column(
        db.Text,
        unique=True,
        nullable=False
    )

    pack_name = db.Column(
        db.Text,
        nullable=False
    )

    author = db.Column(db.Text)

    tray_icon = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    stickers = db.relationship(
        "PackSticker",
        backref="pack",
        cascade="all, delete-orphan"
    )


# ==========================================================
# UNIQUE GLOBAL STICKER ASSET
# ==========================================================

class StickerAsset(db.Model):

    __tablename__ = "sticker_assets"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    hash = db.Column(
        db.Text,
        unique=True,
        nullable=False
    )

    s3_key = db.Column(
        db.Text,
        nullable=False
    )

    mime_type = db.Column(
        db.Text,
        default="image/webp"
    )

    is_animated = db.Column(
        db.Boolean,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# ==========================================================
# PACK <-> STICKER MAPPING
# ==========================================================

class PackSticker(db.Model):

    __tablename__ = "pack_stickers"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    pack_id = db.Column(
        db.Integer,
        db.ForeignKey("sticker_packs.id"),
        nullable=False
    )

    sticker_asset_id = db.Column(
        db.Integer,
        db.ForeignKey("sticker_assets.id"),
        nullable=False
    )

    emoji = db.Column(db.Text)

    position = db.Column(db.Integer)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    sticker_asset = db.relationship(
        "StickerAsset"
    )