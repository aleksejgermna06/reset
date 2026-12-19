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

    import time as _time
    from flask import g as _g
    from sqlalchemy import event as _event

    with flask_app.app_context():
        _engine = db.engine

    @_event.listens_for(_engine, "before_cursor_execute")
    def _q_start(conn, cursor, statement, parameters, context, executemany):
        context._q_t = _time.perf_counter()

    @_event.listens_for(_engine, "after_cursor_execute")
    def _q_end(conn, cursor, statement, parameters, context, executemany):
        try:
            _g.q_count = getattr(_g, "q_count", 0) + 1
            _g.q_time = getattr(_g, "q_time", 0.0) + (_time.perf_counter() - context._q_t)
        except RuntimeError:
            pass

    @flask_app.before_request
    def _timing_start():
        _g.t0 = _time.perf_counter()

    @flask_app.after_request
    def _timing_log(response):
        t0 = getattr(_g, "t0", None)
        if t0 is not None and _request_path_is_api():
            total = _time.perf_counter() - t0
            if total > 1.0:
                flask_app.logger.warning(
                    "SLOW %s %s %.2fs (db: %d queries, %.2fs)",
                    _request_method(), _request_path(), total,
                    getattr(_g, "q_count", 0), getattr(_g, "q_time", 0.0),
                )
        return response

    def _request_path():
        from flask import request as _r
        return _r.path

    def _request_method():
        from flask import request as _r
        return _r.method

    def _request_path_is_api():
        return _request_path().startswith("/api/")

    @flask_app.before_request
    def _reject_blocked_users():
        from flask import request as _request
        from app.models.user import User
        from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

        path = _request.path
        if not path.startswith("/api/") or path.startswith("/api/v1/auth/"):
            return None
        try:
            verify_jwt_in_request(optional=True)
            identity = get_jwt_identity()
        except Exception:
            return None
        if not identity:
            return None
        blocked = (
            db.session.query(User.is_blocked).filter(User.id == int(identity)).scalar()
        )
        if blocked:
            return {"error": "USER_BLOCKED", "message": "Аккаунт заблокирован"}, 403
        return None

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
