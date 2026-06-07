from flask import Flask
from flask_cors import CORS

from config import DATABASE_URL

from postgres_db.db import db

from routes.stickers import stickers_bp
from routes.health import health_bp
from routes.adb import adb_bp
from routes.sticker_routes import sticker_bp


def create_app():
    app = Flask(__name__)

    CORS(app)

    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    app.register_blueprint(stickers_bp)

    app.register_blueprint(health_bp)

    app.register_blueprint(adb_bp)

    app.register_blueprint(sticker_bp)

    return app


app = create_app()


if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(
    host="0.0.0.0",
    port=5050,
    debug=False
)