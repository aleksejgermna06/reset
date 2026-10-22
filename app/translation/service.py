from flask import request, session
from flask_jwt_extended import get_jwt_identity

from app.run import db
from app.translation.constants import DEFAULT_LOCALE, SUPPORTED_LOCALES


def normalize_locale(lang: str | None) -> str:
    if not lang:
        return DEFAULT_LOCALE
    code = lang.strip().lower()[:5]
    if code.startswith("en"):
        return "en"
    if code.startswith("ru"):
        return "ru"
    return DEFAULT_LOCALE


def get_locale_from_request() -> str:
    if lang := session.get("lang"):
        return normalize_locale(lang)

    if lang := request.cookies.get("lang"):
        return normalize_locale(lang)

    accept = request.accept_languages.best_match(list(SUPPORTED_LOCALES))
    return normalize_locale(accept)


def persist_user_language(user_id: int | str, lang: str) -> None:
    from app.models.user import User

    user = db.session.get(User, int(user_id))
    if user:
        user.language = lang
        db.session.commit()


def apply_language(lang: str, user_id: int | str | None = None) -> str:
    locale = normalize_locale(lang)
    if locale not in SUPPORTED_LOCALES:
        locale = DEFAULT_LOCALE

    session["lang"] = locale
    session.modified = True

    if user_id is not None:
        try:
            persist_user_language(user_id, locale)
        except Exception:
            db.session.rollback()

    return locale
