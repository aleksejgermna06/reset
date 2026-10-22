import os
import io
import tempfile
import logging
import requests
from datetime import datetime
from typing import Optional
from flask import current_app
from pydub import AudioSegment

from app import db
from app.models.telegram_integrations import TelegramIntegration

logger = logging.getLogger(__name__)


class VoiceNotificationService:
    """Сервис для отправки голосовых уведомлений"""

    @staticmethod
    def text_to_speech(text: str, lang: str = 'ru', slow: bool = False) -> Optional[bytes]:
        """
        Конвертировать текст в голосовое сообщение

        Args:
            text: Текст для озвучивания
            lang: Язык (ru, en, uz)
            slow: Медленное произношение

        Returns:
            bytes: Аудио в формате MP3
        """
        try:
            from gtts import gTTS
            if len(text) > 500:
                text = text[:497] + "..."

            tts = gTTS(text=text, lang=lang, slow=slow)
            audio_bytes = io.BytesIO()
            tts.write_to_fp(audio_bytes)
            audio_bytes.seek(0)
            return audio_bytes.read()

        except Exception as e:
            logger.error(f"TTS error: {e}")
            return None

    @staticmethod
    def convert_to_ogg(mp3_bytes: bytes) -> Optional[bytes]:
        """
        Конвертировать MP3 в OGG (формат Telegram для голосовых)

        Args:
            mp3_bytes: MP3 аудио в байтах

        Returns:
            bytes: OGG аудио
        """
        try:
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_mp3:
                tmp_mp3.write(mp3_bytes)
                tmp_mp3_path = tmp_mp3.name

            with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp_ogg:
                tmp_ogg_path = tmp_ogg.name

            audio = AudioSegment.from_mp3(tmp_mp3_path)
            audio.export(tmp_ogg_path, format="ogg")

            with open(tmp_ogg_path, 'rb') as f:
                ogg_bytes = f.read()

            os.unlink(tmp_mp3_path)
            os.unlink(tmp_ogg_path)

            return ogg_bytes

        except Exception as e:
            logger.error(f"Convert to OGG error: {e}")
            return None

    @staticmethod
    def send_voice_message(chat_id: str, text: str, lang: str = 'ru',
                           caption: str = None, parse_mode: str = 'HTML') -> bool:
        """
        Отправить голосовое сообщение в Telegram

        Args:
            chat_id: ID чата
            text: Текст для озвучивания
            lang: Язык
            caption: Подпись к голосовому сообщению
            parse_mode: Формат подписи

        Returns:
            bool: Успешно ли отправлено
        """
        try:
            bot_token = current_app.config.get('TELEGRAM_BOT_TOKEN')
            if not bot_token:
                logger.error("Telegram bot token not configured")
                return False

            mp3_bytes = VoiceNotificationService.text_to_speech(text, lang)
            if not mp3_bytes:
                return False

            ogg_bytes = VoiceNotificationService.convert_to_ogg(mp3_bytes)
            if not ogg_bytes:
                logger.warning("OGG conversion failed, using MP3")
                audio_bytes = mp3_bytes
                audio_format = "mp3"
            else:
                audio_bytes = ogg_bytes
                audio_format = "ogg"

            url = f"https://api.telegram.org/bot{bot_token}/sendVoice"

            files = {
                'voice': (f'notification.{audio_format}',
                          io.BytesIO(audio_bytes),
                          f'audio/{audio_format}')
            }

            data = {
                'chat_id': chat_id,
                'parse_mode': parse_mode
            }

            if caption:
                data['caption'] = caption

            response = requests.post(url, data=data, files=files, timeout=30)
            response.raise_for_status()

            logger.info(f"Voice message sent to {chat_id}")
            return response.json().get('ok', False)

        except Exception as e:
            logger.error(f"Send voice message error: {e}")
            try:
                from app.telegram.service import TelegramService
                fallback_text = f"🔊 <b>Голосовое уведомление</b>\n\n{text}"
                if caption:
                    fallback_text = f"{caption}\n\n{fallback_text}"
                return TelegramService.send_message(chat_id, fallback_text)
            except:
                return False

    @staticmethod
    def send_voice_to_user(user_id: int, text: str, title: str = None,
                           lang: str = 'ru', force_text: bool = False) -> bool:
        """
        Отправить голосовое уведомление пользователю

        Args:
            user_id: ID пользователя
            text: Текст для озвучивания
            title: Заголовок (добавляется как подпись)
            lang: Язык
            force_text: Принудительно отправить текстом (для теста)

        Returns:
            bool: Успешно ли отправлено
        """
        try:
            integration = TelegramIntegration.query.filter_by(
                user_id=user_id,
                is_active=True
            ).first()

            if not integration or not integration.chat_id:
                logger.warning(f"User {user_id} has no Telegram integration")
                return False

            from app.models.user_settings import UserSettings
            settings = UserSettings.query.filter_by(user_id=user_id).first()

            if settings and not settings.voice_notifications:
                logger.info(f"User {user_id} disabled voice notifications")

                from app.telegram.service import TelegramService
                full_text = f"{title}\n\n{text}" if title else text
                return TelegramService.send_message(integration.chat_id, full_text)

            if settings and hasattr(settings, 'quiet_hours_enabled') and settings.quiet_hours_enabled:
                current_hour = datetime.now().hour
                if hasattr(settings, 'quiet_hours_start') and hasattr(settings, 'quiet_hours_end'):
                    if settings.quiet_hours_start <= current_hour <= settings.quiet_hours_end:

                        from app.telegram.service import TelegramService
                        full_text = f"{title}\n\n{text}" if title else f"{text}"
                        return TelegramService.send_message(integration.chat_id, full_text)

            caption = None
            if title:
                caption = f"🔊 <b>{title}</b>"

            if not force_text:
                success = VoiceNotificationService.send_voice_message(
                    chat_id=integration.chat_id,
                    text=text,
                    lang=lang,
                    caption=caption,
                    parse_mode='HTML'
                )

                if success:
                    logger.info(f"Voice notification sent to user {user_id}")
                    return True

            from app.telegram.service import TelegramService
            full_text = f"🔊 <b>Голосовое уведомление</b>\n\n"
            if title:
                full_text += f"<b>{title}</b>\n\n"
            full_text += text

            return TelegramService.send_message(
                chat_id=integration.chat_id,
                text=full_text,
                parse_mode='HTML'
            )

        except Exception as e:
            logger.error(f"Send voice to user error: {e}")
            return False

    @staticmethod
    def get_audio_duration(audio_bytes: bytes) -> int:
        """Получить длительность аудио в секундах"""
        try:
            from mutagen.mp3 import MP3
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name

            audio = MP3(tmp_path)
            duration = int(audio.info.length)

            os.unlink(tmp_path)
            return duration

        except Exception as e:
            logger.error(f"Get audio duration error: {e}")
            return 0