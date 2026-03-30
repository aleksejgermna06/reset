from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from app.config import DevelopmentConfig, ProdConfig


db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name = "development"):
    app = Flask(__name__)



    if config_name == "development":
        app.config.from_object(DevelopmentConfig)
    else:
        app.config.from_object(ProdConfig)

    db.init_app(app)
    migrate.init_app(app,db)

    from app.models.user import User, Profile
    from app.routes.health import health_bp

    app.register_blueprint(health_bp)

    return app