import requests
import logging
from typing import Optional
from flask import current_app
from app import db
from app.models.telegram_integrations import TelegramIntegration
from datetime import datetime

logger = logging.getLogger(__name__)


class TelegramService:

    @staticmethod
    def get_bot_token() -> Optional[str]:
        return current_app.config.get('TELEGRAM_BOT_TOKEN')

    @staticmethod
    def get_bot_info() -> Optional[dict]:
        bot_token = TelegramService.get_bot_token()
        if not bot_token:
            return None

        url = f"https://api.telegram.org/bot{bot_token}/getMe"

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data.get("ok"):
                return data.get("result")
            return None
        except Exception as e:
            logger.error(f"Failed to get bot info: {e}")
            return None

    @staticmethod
    def send_message(chat_id: str, text: str, reply_markup: dict = None) -> bool:
        bot_token = TelegramService.get_bot_token()
        if not bot_token:
            logger.error("Telegram bot token not configured")
            return False

        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }

        if reply_markup:
            payload["reply_markup"] = reply_markup

        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False

    @staticmethod
    def send_to_user(user_id: int, title: str, message: str, buttons: list = None) -> bool:
        integration = TelegramIntegration.query.filter_by(
            user_id=user_id,
            is_active=True
        ).first()

        if not integration or not integration.chat_id:
            return False

        full_message = f"{title}\n\n{message}\n\n<i>Detective for Plants 🌿</i>"

        reply_markup = None
        if buttons:
            reply_markup = {
                "inline_keyboard": [[{
                    "text": btn["text"],
                    "callback_data": btn["callback_data"]
                } for btn in buttons]]
            }

        success = TelegramService.send_message(
            chat_id=integration.chat_id,
            text=full_message,
            reply_markup=reply_markup
        )

        if success:
            integration.notifications_sent += 1
            integration.last_notification_at = datetime.utcnow()
        else:
            integration.notifications_failed += 1

        db.session.commit()
        return success

    @staticmethod
    def start_verification(user_id: int, chat_id: str) -> dict:

        existing = TelegramIntegration.query.filter_by(chat_id=chat_id).first()
        if existing and existing.user_id != user_id:
            return {"error": "Этот Telegram уже привязан к другому аккаунту"}

        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()

        if not integration:
            integration = TelegramIntegration(
                user_id=user_id,
                chat_id=chat_id,
                is_active=False
            )
            db.session.add(integration)
        else:
            integration.chat_id = chat_id
            integration.is_active = False

        code = integration.generate_verification_code()

        return {
            "success": True,
            "message": "Код подтверждения отправлен в Telegram",
            "code": code
        }

    @staticmethod
    def send_to_chat_id(chat_id: str, message: str) -> bool:
        """Отправить сообщение по chat_id"""
        return TelegramService.send_message(chat_id, message)

    @staticmethod
    def verify_code(user_id: int, code: str) -> dict:
        """Подтвердить код верификации"""
        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()

        if not integration:
            return {"error": "Сессия не найдена. Начните с /start"}

        if integration.verify(code):
            return {"success": True, "message": "Telegram успешно подключен!"}
        else:
            return {"error": "Неверный или просроченный код"}

    @staticmethod
    def disconnect(user_id: int) -> dict:
        """Отключить Telegram уведомления"""
        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()

        if integration:
            integration.is_active = False
            db.session.commit()
            return {"success": True, "message": "Telegram отключен"}

        return {"error": "Интеграция не найдена"}

    @staticmethod
    def get_status(user_id: int) -> dict:
        """Получить статус интеграции"""
        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()

        if integration and integration.is_active:
            return {
                "is_active": True,
                "chat_id": integration.chat_id,
                "verified_at": integration.verified_at.isoformat() if integration.verified_at else None,
                "notifications_sent": integration.notifications_sent,
                "notifications_failed": integration.notifications_failed,
                "last_notification_at": integration.last_notification_at.isoformat() if integration.last_notification_at else None
            }
        else:
            return {"is_active": False}




