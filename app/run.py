from flask import Flask, Blueprint
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from app.core.config import Config
from flask_jwt_extended import JWTManager
from flask_restx import Api


from flask_injector import FlaskInjector
from app.container_registry import registry
import os
from flask_mail import Mail
from app.frontend.routers import frontend_bp

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
mail = Mail()

api = Api(
    title='Detective for Plants API',
    version='1.0',
    description='API для определения болезней растений',
    doc='/docs',
    authorizations={
        'Bearer Auth': {
            'type': 'apiKey',
            'in': 'header',
            'name': 'Authorization',
            'description': 'Введите: Bearer ваш_токен'
        }
    },
    security='Bearer Auth'
)


def create_app(config_object=None):
    flask_app = Flask(__name__)

    if config_object is not None:
        flask_app.config.from_object(config_object)
    else:
        flask_app.config.from_object(Config)

    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    jwt.init_app(flask_app)

    api_bp = Blueprint("api_v1", __name__, url_prefix="/api/v1")
    from app.core.dependencies import register_api_namespaces
    from app.core.error_handlers.error_handlers import register_error_handlers

    register_api_namespaces(api)
    register_error_handlers(api)

    api.init_app(api_bp)

    flask_app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
    flask_app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    flask_app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    flask_app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
    flask_app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
    flask_app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER')

    mail.init_app(flask_app)

    flask_app.register_blueprint(api_bp)
    flask_app.register_blueprint(frontend_bp)

    import app.models

    FlaskInjector(app=flask_app, modules=[registry])
    return flask_app