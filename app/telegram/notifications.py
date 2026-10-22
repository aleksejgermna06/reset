from app.telegram.service import TelegramService
from app.telegram.voice_notifications import VoiceNotificationService
from app.models.user_settings import UserSettings
import logging

logger = logging.getLogger(__name__)


def send_telegram_notification(user_id: int, title: str, message: str,
                               request_id: int = None, use_voice: bool = True):
    """
    Отправить уведомление пользователю (голосом или текстом)
    """
    try:
        settings = UserSettings.query.filter_by(user_id=user_id).first()

        notification_type = 'status_change'
        if 'сообщение' in title.lower() or 'message' in title.lower():
            notification_type = 'new_message'
        elif 'оплат' in title.lower() or 'payment' in title.lower():
            notification_type = 'payment'
        elif 'напомина' in title.lower() or 'remind' in title.lower():
            notification_type = 'reminder'

        if settings and settings.notification_types:
            if not settings.notification_types.get(notification_type, True):
                logger.info(f"Notification type {notification_type} disabled for user {user_id}")
                return False

        if not use_voice or (settings and not settings.voice_notifications):
            return TelegramService.send_to_user(
                user_id=user_id,
                title=title,
                message=message
            )

        lang = settings.voice_language if settings else 'ru'
        slow = settings.voice_speed == 'slow' if settings else False

        voice_text = f"{title}. {message}" if title else message

        success = VoiceNotificationService.send_voice_to_user(
            user_id=user_id,
            text=voice_text,
            title=title,
            lang=lang
        )

        if not success:
            logger.warning(f"Voice notification failed for user {user_id}, sending text")
            return TelegramService.send_to_user(
                user_id=user_id,
                title=title,
                message=message
            )

        return success

    except Exception as e:
        logger.error(f"Send notification error: {e}")
        try:
            return TelegramService.send_to_user(
                user_id=user_id,
                title=title,
                message=message
            )
        except:
            return False


def send_voice_notification_batch(user_ids: list, title: str, message: str):
    """
    Отправить голосовые уведомления нескольким пользователям (для админов)
    """
    success_count = 0
    for user_id in user_ids:
        try:
            if send_telegram_notification(user_id, title, message, use_voice=True):
                success_count += 1
        except Exception as e:
            logger.error(f"Batch notification error for user {user_id}: {e}")

    return success_count