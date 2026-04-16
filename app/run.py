from flask import Flask, Blueprint
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from app.core.config import Config
from flask_jwt_extended import JWTManager
from flask_restx import Api


from flask_injector import FlaskInjector
from injector import singleton
from app.configure import configure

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


# def configure(binder):
#     from app.auth.repository import UserRepository
#     from app.auth.service import UserService
#     from app.expert.service import ExpertService
#     from app.health.service import HealthService
#     from app.requests.repository import RequestRepository
#     from app.requests.service import PhotoService, RequestService
#     from app.uploads.service import UploadService
#
#     binder.bind(UserRepository, to=UserRepository, scope=singleton)
#     #binder.bind(RequestRepository, to=RequestRepository, scope=singleton)
#     binder.bind(UserService, to=UserService, scope=singleton)
#     binder.bind(RequestService, to=RequestService, scope=singleton)
#     binder.bind(ExpertService, to=ExpertService, scope=singleton)
#     binder.bind(HealthService, to=HealthService, scope=singleton)
#     binder.bind(UploadService, to=UploadService, scope=singleton)
#     binder.bind(RequestRepository, to=lambda i: RequestRepository(db.session))
#     binder.bind(SQLAlchemy, to=db, scope=singleton)
#     binder.bind(PhotoService, to=PhotoService, scope=singleton)



def create_app(config_object=None):
    flask_app = Flask(__name__)

    if config_object is not None:
        flask_app.config.from_object(config_object)
    else:
        flask_app.config.from_object(Config)

    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    jwt.init_app(flask_app)

    from app.core.dependencies import register_api_namespaces
    from app.core.error_handlers.error_handlers import register_error_handlers

    register_api_namespaces(api)
    register_error_handlers(api)

    api.init_app(api_bp)


    flask_app.register_blueprint(api_bp)

    import app.models

    FlaskInjector(app=flask_app, modules=[configure])
    return flask_app