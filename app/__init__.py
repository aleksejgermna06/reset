from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from app.config import DevelopmentConfig, ProdConfig, TestingConfig
from flask_jwt_extended import JWTManager
from flask_restx import Api



db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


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





def create_app(config_name = "development"):
    app = Flask(__name__)

    configs = {
        "development": DevelopmentConfig,
        "production": ProdConfig,
        "testing": TestingConfig
    }

    config_obj = configs.get(config_name, DevelopmentConfig)
    app.config.from_object(config_obj)

    #if config_name == "development":
    #    app.config.from_object(DevelopmentConfig)
    #else:
    #    app.config.from_object(ProdConfig)

    db.init_app(app)
    migrate.init_app(app,db)
    jwt.init_app(app)
    api.init_app(app)

    from app.models.user import User, Profile
    from app.routes.health import health_ns
    from app.routes.auth import auth_ns
    from app.routes.requests import requests_ns
    from app.routes.uploads import uploads_ns

    api.add_namespace(auth_ns, path='/auth')
    api.add_namespace(health_ns, path='/health')
    api.add_namespace(requests_ns, path="/api/v1/requests")
    api.add_namespace(uploads_ns, path="/uploads")

    return app