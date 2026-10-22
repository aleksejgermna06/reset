from flask import make_response, redirect, request, session
from flask_babel import refresh
from flask_jwt_extended import get_jwt_identity, jwt_required, verify_jwt_in_request
from flask_restx import Namespace, Resource

from app.translation.service import apply_language, normalize_locale

translation_ns = Namespace("translation", description="Переводы / i18n")


def _redirect_target() -> str:
    target = request.args.get("redirect") or request.referrer or "/"
    if target.startswith("/") and not target.startswith("//"):
        return target
    return "/"


def _response_with_locale(lang: str, *, redirect_url: str | None = None):
    refresh()
    if redirect_url is not None:
        resp = make_response(redirect(redirect_url))
    else:
        resp = make_response({"message": "Language updated", "lang": lang}, 200)
    resp.set_cookie("lang", lang, max_age=365 * 24 * 3600, samesite="Lax")
    return resp


@translation_ns.route("/set-language/<string:lang>")
class SetLanguage(Resource):
    @jwt_required(optional=True)
    def post(self, lang):
        """Установить язык (для авторизованных — сохраняется в профиле)."""
        locale = normalize_locale(lang)
        user_id = None
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
        except Exception:
            user_id = None

        locale = apply_language(locale, user_id=user_id)
        return _response_with_locale(locale)

    def get(self, lang):
        """Переключить язык без авторизации (редирект + cookie)."""
        locale = apply_language(normalize_locale(lang))
        return _response_with_locale(locale, redirect_url=_redirect_target())


@translation_ns.route("/language")
class CurrentLanguage(Resource):
    def get(self):
        """Текущий язык интерфейса."""
        lang = session.get("lang") or request.cookies.get("lang") or "ru"
        return {"lang": normalize_locale(lang)}, 200
