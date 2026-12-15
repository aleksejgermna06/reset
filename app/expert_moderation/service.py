import logging
import os
from typing import Dict, Any, Optional
from injector import inject
from app.auth.enums.user_role_enum import UserRole
from app.requests.enums.statuses import ResponseStatus
from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from app.expert_moderation.repository import ExpertModerationRepository
from app.tasks.mail_push_sms import EmailService

logger = logging.getLogger(__name__)

# Типы уведомлений (фронт знает про них: иконки в колокольчике)
NOTIF_EXPERT_APPROVED = "expert_application_approved"
NOTIF_EXPERT_DECLINED = "expert_application_declined"


def get_current_user_id() -> int:
    from flask_jwt_extended import get_jwt_identity
    return int(get_jwt_identity())

class ExpertModerationService:

    @inject
    def __init__(self, repository: ExpertModerationRepository):
        self._repo = repository

    def _notify(self, user_id: int, notif_type: str, message: str) -> None:
        """In-app уведомление пользователю (колокольчик + websocket `new_notification`).

        TODO: подключить ваш сервис уведомлений, например:
            NotificationService.create(user_id=user_id, type=notif_type, message=message)
        Ошибка уведомления не должна ломать модерацию, поэтому всё в try/except.
        """
        try:
            pass  # <- сюда вызов вашего сервиса уведомлений
        except Exception:
            logger.exception("Не удалось создать уведомление %s для user_id=%s", notif_type, user_id)

    def get_my_application(self, user_id: int) -> Dict[str, Any]:
        application = self._repo.get_latest_application(user_id)
        if not application:
            return {"application": None}
        return {
            "application": {
                "id": application.id,
                "status": application.status.value,
                "rejection_comment": application.rejection_comment,
                "created_at": application.created_at.isoformat() if application.created_at else None,
            }
        }

    def apply_for_expert(self, user_id: int, note: str) -> Dict[str, Any]:
        user = self._repo.get_user_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if user.role == UserRole.EXPERT:
            raise ServiceError(code=ErrorCode.ALREADY_EXPERT, message="Уже эксперт")

        pending = self._repo.get_pending_application(user_id)
        if pending:
            raise ServiceError(code=ErrorCode.PENDING_APPLICATION_EXISTS, message="Заявка уже отправлена")

        application = self._repo.create_application(user_id, note)

        form_url = os.getenv("EXPERT_FORM_URL")

        EmailService.send_expert_request_email(
            user_email=user.email,
            username=user.username,
            form_url=form_url
        )

        return {
            "id": application.id,
            "status": application.status.value,
            "message": "Заявка отправлена"
        }

    def get_applications(self, admin_id: int, status: Optional[str] = None, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        admin = self._repo.get_user_by_id(admin_id)
        if not admin or admin.role != UserRole.ADMIN:
            raise ServiceError(code=ErrorCode.FORBIDDEN)

        items, total = self._repo.get_applications(status, page, per_page)

        result = []
        for app in items:
            expert = self._repo.get_user_by_id(app.expert_id)
            result.append({
                "id": app.id,
                "expert_id": app.expert_id,
                "expert_name": expert.username if expert else None,
                "expert_email": expert.email if expert else None,
                "status": app.status.value,
                "note": app.note,
                "rejection_comment": app.rejection_comment,
                "created_at": app.created_at.isoformat() if app.created_at else None,
            })

        return {
            "items": result,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page
        }

    def process_application(self, application_id: int, admin_id: int, status: str, reason: Optional[str] = None) -> Dict[str, Any]:
        admin = self._repo.get_user_by_id(admin_id)

        if not admin or admin.role != UserRole.ADMIN:
            raise ServiceError(code=ErrorCode.FORBIDDEN)

        application = self._repo.get_application_by_id(application_id)
        if not application:
            raise ServiceError(code=ErrorCode.APPLICATION_NOT_FOUND)

        if application.status != ResponseStatus.PENDING:
            raise ServiceError(code=ErrorCode.APPLICATION_ALREADY_PROCESSED)

        expert = self._repo.get_user_by_id(application.expert_id)

        # фронт/DTO используют "approve", внутри всегда "approved"
        if status == "approve":
            status = "approved"

        if status == "approved":
            application = self._repo.approve_application(application, admin_id)
            message = "Заявка одобрена"
            EmailService.send_expert_approved_email(expert.email, expert.username)
            self._notify(expert.id, NOTIF_EXPERT_APPROVED,
                         "Ваша заявка на статус эксперта одобрена.")

        elif status == "declined":
            if not reason:
                raise ServiceError(code=ErrorCode.REJECTION_REASON_REQUIRED)
            application = self._repo.decline_application(application, admin_id, reason)
            message = "Заявка отклонена"
            EmailService.send_expert_declined_email(expert.email, expert.username, reason)
            self._notify(expert.id, NOTIF_EXPERT_DECLINED,
                         f"Ваша заявка на статус эксперта отклонена. Причина: {reason}. Вы можете подать повторную заявку.")
        else:
            raise ServiceError(code=ErrorCode.INVALID_ACTION)

        return {
            "id": application.id,
            "status": application.status.value,
            "message": message
        }