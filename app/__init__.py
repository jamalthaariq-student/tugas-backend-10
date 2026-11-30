import os
import logging
from flask import Flask
from app.config import Config
from app.extensions import mongo
from app.models import db
from app.models.user_model import User  # noqa: F401
from app.models.land_model import Land  # noqa: F401
from app.models.plant_model import Plant  # noqa: F401
from app.routes.user_routes import user_bp
from app.routes.land_routes import land_bp
from app.routes.plant_routes import plant_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.validation_routes import val_bp
from app.utils.activity_logger import log_activity
from app.utils.error_handlers import register_error_handlers


def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def create_app():
    configure_logging()
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inisialisasi Database ORM (MySQL) & NoSQL (MongoDB)
    db.init_app(app)
    mongo.init_app(app)

    # Registrasi seluruh Blueprint (Pertemuan 7, 9, dan 10)
    app.register_blueprint(user_bp)
    app.register_blueprint(land_bp)
    app.register_blueprint(plant_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(val_bp)

    # Global Error Handlers (400, 404, 405, 500) & Activity Logger
    register_error_handlers(app)
    app.after_request(log_activity)

    with app.app_context():
        db.create_all()

    return app