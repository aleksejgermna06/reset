import os

from dotenv import load_dotenv
from flask import Blueprint, Flask
from flask_injector import FlaskInjector
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_migrate import Migrate
from flask_restx import Api
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy

from app.container_registry import registry
from app.core.config import Config
from app.frontend.routers import frontend_bp

load_dotenv()
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
mail = Mail()
socketio = SocketIO(
    cors_allowed_origins="*",
    message_queue=os.environ.get("REDIS_URL", "redis://redis:6379/0"),
)

api = Api(
    title="Detective for Plants API",
    version="1.0",
    description="API для определения болезней растений",
    doc="/docs",
    authorizations={
        "Bearer Auth": {
            "type": "apiKey",
            "in": "header",
            "name": "Authorization",
            "description": "Введите: Bearer ваш_токен",
        }
    },
    security="Bearer Auth",
)


def create_app(config_object=None, enable_swagger=True):
    flask_app = Flask(__name__)

    if config_object is not None:
        flask_app.config.from_object(config_object)
    else:
        flask_app.config.from_object(Config)

    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    jwt.init_app(flask_app)

    from werkzeug.middleware.proxy_fix import ProxyFix

    flask_app.wsgi_app = ProxyFix(flask_app.wsgi_app, x_proto=1, x_host=1, x_for=1)

    api_bp = Blueprint("api_v1", __name__, url_prefix="/api/v1")
    from app.core.dependencies import register_api_namespaces
    from app.core.error_handlers.error_handlers import register_error_handlers

    register_api_namespaces(api)
    register_error_handlers(api)

    if enable_swagger:
        api.init_app(api_bp)

    flask_app.config["MAIL_SERVER"] = os.environ.get("MAIL_SERVER")
    flask_app.config["MAIL_PORT"] = int(os.environ.get("MAIL_PORT", 587))
    flask_app.config["MAIL_USE_TLS"] = (
        os.environ.get("MAIL_USE_TLS", "True").lower() == "true"
    )
    flask_app.config["MAIL_USERNAME"] = os.environ.get("MAIL_USERNAME")
    flask_app.config["MAIL_PASSWORD"] = os.environ.get("MAIL_PASSWORD")
    flask_app.config["MAIL_DEFAULT_SENDER"] = os.environ.get("MAIL_DEFAULT_SENDER")

    mail.init_app(flask_app)

    from app.core.rate_limiters import init_rate_limiter
    from app.translation import init_translation
    from app.dialogues.ai_assistant import bot_bp
    from app.satellite.routes import satellite_bp
    from app.miniapp import miniapp_bp

    init_translation(flask_app)
    init_rate_limiter(flask_app)
    flask_app.register_blueprint(api_bp)
    flask_app.register_blueprint(frontend_bp)
    flask_app.register_blueprint(bot_bp)
    flask_app.register_blueprint(miniapp_bp)
    flask_app.register_blueprint(satellite_bp, url_prefix='/satellite')

    from app.telegram.webhook import telegram_bp

    flask_app.register_blueprint(telegram_bp)
    # async_mode='threading',             gevent
    socketio.init_app(
        flask_app,
        async_mode="threading",
        cors_allowed_origins="*",
        ping_timeout=60,
        ping_interval=25,
        message_queue=os.environ.get("REDIS_URL", "redis://redis:6379/0"),
    )

    from app.chats.sockets import register_chat_sockets

    register_chat_sockets()

    FlaskInjector(app=flask_app, modules=[registry])

    from flask import url_for as _flask_url_for
    flask_app.jinja_env.globals['url_for'] = _flask_url_for

    print("=== ALL ROUTES ===")
    for rule in flask_app.url_map.iter_rules():
        if "referral" in str(rule):
            print(f"  Found referral route: {rule}")

    from app.video import register_video_module

    register_video_module(flask_app, api, socketio)

    return flask_app
