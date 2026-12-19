from app import db
from app.models.complaint import Complaint, ComplaintStatus
from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ComplaintService:

    @staticmethod
    def create_complaint(user_id: int, complaint_type: str, target_id: int = None,
                         text: str = None, voice_note_url: str = None,
                         voice_note_duration: int = None, transcription: str = None) -> dict:
        """Создать новую жалобу"""

        if not text and not voice_note_url:
            raise ServiceError(code=ErrorCode.VALIDATION_ERROR,
                               message="Укажите текст или голосовое сообщение")

        complaint = Complaint(
            user_id=user_id,
            complaint_type=complaint_type,
            target_id=target_id,
            text=text,
            voice_note_url=voice_note_url,
            voice_note_duration=voice_note_duration,
            transcription=transcription,
            status=ComplaintStatus.PENDING
        )

        db.session.add(complaint)
        db.session.commit()

        ComplaintService._notify_admins(complaint)

        return complaint.to_dict()

    @staticmethod
    def get_user_complaints(user_id: int, limit: int = 10, offset: int = 0) -> dict:
        """Получить жалобы пользователя"""
        complaints = Complaint.query.filter_by(user_id=user_id) \
            .order_by(Complaint.created_at.desc()) \
            .limit(limit).offset(offset).all()

        total = Complaint.query.filter_by(user_id=user_id).count()

        return {
            "complaints": [c.to_dict() for c in complaints],
            "total": total,
            "limit": limit,
            "offset": offset
        }

    @staticmethod
    def update_status(complaint_id: int, status: str, admin_id: int,
                      admin_response: str = None) -> dict:
        """Обновить статус жалобы (для админов)"""
        complaint = Complaint.query.get(complaint_id)
        if not complaint:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Жалоба не найдена")

        complaint.status = status
        complaint.admin_response = admin_response
        complaint.resolved_by = admin_id

        if status in [ComplaintStatus.RESOLVED, ComplaintStatus.REJECTED]:
            complaint.resolved_at = datetime.utcnow()

        db.session.commit()

        return complaint.to_dict()

    @staticmethod
    def get_all_complaints(status: str = None, limit: int = 50, offset: int = 0) -> dict:
        """Получить все жалобы (для админов)"""
        query = Complaint.query
        if status:
            query = query.filter_by(status=status)

        complaints = query.order_by(Complaint.created_at.desc()) \
            .limit(limit).offset(offset).all()

        total = query.count()

        return {
            "complaints": [c.to_dict() for c in complaints],
            "total": total,
            "limit": limit,
            "offset": offset
        }

    @staticmethod
    def _notify_admins(complaint: Complaint):
        """Уведомить админов о новой жалобе"""
        from app.telegram.service import TelegramService
        from app.models.user import User

        admins = User.query.filter_by(role='admin').all()

        message = f"⚠️ <b>Новая жалоба #{complaint.id}</b>\n\n" \
                  f"👤 Пользователь: @{complaint.user.username}\n" \
                  f"📋 Тип: {complaint.complaint_type}\n" \
                  f"🎯 ID цели: {complaint.target_id or 'Не указан'}\n"

        if complaint.text:
            message += f"📝 Текст: {complaint.text[:200]}\n"
        if complaint.voice_note_url:
            message += f"🎙️ Голосовое сообщение: {complaint.voice_note_url}\n"

        message += f"\n/admin_complaint_{complaint.id} - для просмотра"

        for admin in admins:
            if admin.telegram_integration and admin.telegram_integration.is_active:
                TelegramService.send_message(
                    chat_id=admin.telegram_integration.chat_id,
                    text=message
                )