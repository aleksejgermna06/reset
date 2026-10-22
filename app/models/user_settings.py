from app import db
from datetime import datetime


class UserSettings(db.Model):
    """Настройки пользователя для Telegram бота"""
    __tablename__ = 'user_settings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)

    # Настройки уведомлений
    voice_notifications = db.Column(db.Boolean, default=True)
    text_notifications = db.Column(db.Boolean, default=True)

    # Тихие часы (не отправлять уведомления)
    quiet_hours_enabled = db.Column(db.Boolean, default=False)
    quiet_hours_start = db.Column(db.Integer, default=22)  # 22:00
    quiet_hours_end = db.Column(db.Integer, default=8)  # 08:00

    # Язык голосовых уведомлений
    voice_language = db.Column(db.String(2), default='ru')  # ru, en, uz

    # Скорость речи
    voice_speed = db.Column(db.String(10), default='normal')  # normal, slow

    # Тип уведомлений
    notification_types = db.Column(db.JSON, default={
        'status_change': True,
        'new_message': True,
        'payment': True,
        'reminder': True,
        'promotion': False
    })

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'voice_notifications': self.voice_notifications,
            'text_notifications': self.text_notifications,
            'quiet_hours_enabled': self.quiet_hours_enabled,
            'quiet_hours_start': self.quiet_hours_start,
            'quiet_hours_end': self.quiet_hours_end,
            'voice_language': self.voice_language,
            'voice_speed': self.voice_speed,
            'notification_types': self.notification_types
        }