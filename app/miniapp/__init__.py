"""Telegram Mini App для Detective for Plants.

Подключение:
    from app.miniapp import miniapp_bp
    app.register_blueprint(miniapp_bp)

Конфиг: TELEGRAM_BOT_TOKEN, ANTHROPIC_API_KEY,
необязательно: MINIAPP_VISION_MODEL, MINIAPP_INITDATA_TTL, BYN_PER_STAR.
"""
from .routes import miniapp_bp

__all__ = ["miniapp_bp"]
