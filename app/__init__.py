from flask import Flask, Blueprint
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from app.config import Config
from flask_jwt_extended import JWTManager
from flask_restx import Api



db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

api_bp = Blueprint("api_v1", __name__, url_prefix="/api/v1")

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

    api.init_app(api_bp)

    from app.routes.register import register_api_namespaces

    register_api_namespaces(api)
    flask_app.register_blueprint(api_bp)

    import app.models

    return flask_app
