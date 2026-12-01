
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

from config import Config

db = SQLAlchemy()
login_manager = LoginManager()


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)
    app.logger.setLevel(app.config["LOG_LEVEL"])

    db.init_app(app)
    login_manager.init_app(app)

    from app import models

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.User, int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        app.logger.warning("Unauthenticated request rejected")
        return jsonify({
            "error": "Please login first"
        }), 401

    from app.routes import main
    app.register_blueprint(main)

    from app.errors import register_error_handlers
    register_error_handlers(app)

    app.logger.info("Flask application initialized")

    return app
