from flask_babel import Babel

from app.translation.constants import DEFAULT_LOCALE
from app.translation.service import get_locale_from_request

babel = Babel()


def init_translation(app):
    babel.init_app(app, locale_selector=get_locale_from_request)

    @app.context_processor
    def inject_i18n():
        from app.translation.constants import LANGUAGE_LABELS, SUPPORTED_LOCALES
        from flask_babel import get_locale

        current = str(get_locale())
        return {
            "current_locale": current,
            "supported_locales": sorted(SUPPORTED_LOCALES),
            "language_labels": LANGUAGE_LABELS,
            "default_locale": DEFAULT_LOCALE,
        }
