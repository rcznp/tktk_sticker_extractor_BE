from app import app
from postgres_db.db import db

with app.app_context():
    db.create_all()