import logging
from datetime import timedelta

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from app.models import User
from app.models.telegram_integrations import TelegramIntegration

from .security import rate_limit, sniff_image, validate_init_data
from .services import DiagnosisService, PaymentService, ProfileService, RequestService

log = logging.getLogger(__name__)
miniapp_bp = Blueprint("miniapp", __name__, url_prefix="/miniapp",
                       static_folder="static", static_url_path="/static")
api = "/api"


def _user():
    return User.query.get(int(get_jwt_identity()))


@miniapp_bp.after_request
def headers(resp):
    resp.headers["Cache-Control"] = "no-store" if request.path.startswith("/miniapp/api") else resp.headers.get("Cache-Control", "")
    resp.headers["Content-Security-Policy"] = "frame-ancestors https://web.telegram.org https://*.telegram.org"
    return resp


@miniapp_bp.route("/")
def index():
    return send_from_directory(miniapp_bp.static_folder, "index.html")


@miniapp_bp.route(api + "/auth", methods=["POST"])
def auth():
    cfg = current_app.config
    tg = validate_init_data((request.get_json(silent=True) or {}).get("init_data", ""),
                            cfg["TELEGRAM_BOT_TOKEN"], cfg.get("MINIAPP_INITDATA_TTL", 3600))
    if not tg:
        return jsonify(error="invalid_init_data"), 401
    integ = TelegramIntegration.query.filter_by(chat_id=str(tg["id"]), is_active=True).first()
    if not integ:
        return jsonify(error="not_linked"), 403
    if getattr(integ.user, "is_blocked", False):
        return jsonify(error="blocked"), 403
    return jsonify(token=create_access_token(identity=str(integ.user.id), expires_delta=timedelta(hours=2)))


@miniapp_bp.route(api + "/me")
@jwt_required()
def me():
    return jsonify(ProfileService.me(_user()))


@miniapp_bp.route(api + "/requests")
@jwt_required()
def requests_list():
    return jsonify(RequestService.list_for(_user()))


@miniapp_bp.route(api + "/settings", methods=["GET", "PUT"])
@jwt_required()
def settings():
    u = _user()
    if request.method == "PUT":
        return jsonify(ProfileService.update_settings(u, request.get_json(silent=True) or {}))
    return jsonify(ProfileService.get_settings(u))


@miniapp_bp.route(api + "/pay/<int:request_id>", methods=["POST"])
@jwt_required()
@rate_limit(5, 60)
def pay(request_id):
    url = PaymentService.invoice_link(_user(), request_id)
    return (jsonify(invoice_url=url), 200) if url else (jsonify(error="invoice_unavailable"), 400)


@miniapp_bp.route(api + "/diagnose", methods=["POST"])
@jwt_required()
@rate_limit(5, 300)
def diagnose():
    f = request.files.get("photo")
    raw = f.read(5 * 1024 * 1024 + 1) if f else b""
    if not raw or len(raw) > 5 * 1024 * 1024:
        return jsonify(error="bad_photo"), 400
    mt = sniff_image(raw)
    if not mt:
        return jsonify(error="bad_photo"), 400
    try:
        return jsonify(DiagnosisService.analyze(raw, mt))
    except Exception:
        log.exception("diagnosis failed")
        return jsonify(error="diagnose_failed"), 502