import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List

from injector import inject

from app import db
from app.auth.enums.user_role_enum import UserRole
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.diagnoses.dto import DiagnosisResponseDTO, RequestDetailsDTO
from app.diagnoses.repository import DiagnosisRepository
from app.expert.dto import DiagnosisInput
from app.models import Diagnosis, ExpertResponse, Notification, RecoveryTracker, Request
from app.profiles.enums.notification_type_enum import NotificationType
from app.profiles.enums.tracker_status_enum import TrackerStatus
from app.requests.enums.statuses import RequestStatus, ResponseStatus
from app.requests.repository import RequestRepository

logger = logging.getLogger(__name__)


def format_datetime(dt):
    return dt.isoformat() if dt and isinstance(dt, datetime) else None


class DiagnosisService:
    @inject
    def __init__(
        self,
        request_repository: RequestRepository,
        diagnosis_repository: DiagnosisRepository,
    ):
        self._requests = request_repository
        self._diagnoses = diagnosis_repository

    def get_diagnosis_by_request(self, request_id: int) -> Dict[str, Any]:
        diagnosis = self._diagnoses.get_diagnosis_by_request_id(request_id)

        if not diagnosis:
            raise ServiceError(
                code=ErrorCode.DIAGNOSIS_NOT_FOUND,
                message=f"No diagnosis found for request {request_id}",
            )

        dto = DiagnosisResponseDTO.from_orm(diagnosis)
        return dto.model_dump(mode="json")

    def get_request_with_details(self, request_id: int, user_id: int) -> dict:
        request_obj = self._validate_request_access(request_id, user_id)
        diagnosis = self._diagnoses.get_diagnosis_by_request_id(request_id)

        recovery_tracker = None
        if diagnosis:
            recovery_tracker = self._diagnoses.get_recovery_tracker_by_diagnosis_id(
                diagnosis.id
            )

        dto = RequestDetailsDTO.from_orm(
            request_obj=request_obj, diagnosis=diagnosis, tracker=recovery_tracker
        )

        return dto.model_dump(mode="json")

    def create_or_update_follow_up(
        self, request_id: int, user_id: int, photos: List[str], comment: str = None
    ) -> Dict[str, Any]:
        if not photos:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="At least one photo is required",
            )

        request_obj = self._validate_request_access(request_id, user_id)

        if request_obj.status not in [
            RequestStatus.DIAGNOSED,
            RequestStatus.IN_PROGRESS,
        ]:
            raise ServiceError(
                code=ErrorCode.INVALID_REQUEST_STATUS,
                message=f"Cannot add follow-up to request with status {request_obj.status}",
            )

        diagnosis = self._diagnoses.get_diagnosis_by_request_id(request_id)
        if not diagnosis:
            raise ServiceError(
                code=ErrorCode.DIAGNOSIS_NOT_FOUND,
                message="Cannot create follow-up without diagnosis",
            )

        tracker = self._diagnoses.get_recovery_tracker_by_diagnosis_id(diagnosis.id)
        if tracker:
            if tracker.status == "completed":
                raise ServiceError(
                    code=ErrorCode.TRACKER_ALREADY_COMPLETED,
                    message="Treatment is already completed",
                )

            scheduled_date = datetime.utcnow() + timedelta(days=14)
            tracker = self._diagnoses.update_recovery_tracker(
                tracker, photos, scheduled_date
            )
        else:
            scheduled_date = datetime.utcnow() + timedelta(days=14)
            tracker = self._diagnoses.create_recovery_tracker(
                diagnosis_id=diagnosis.id,
                client_id=user_id,
                scheduled_date=scheduled_date,
                photos=photos,
            )

        if comment:
            self._diagnoses.create_treatment_history(
                diagnosis_id=diagnosis.id,
                client_id=user_id,
                tracker_id=tracker.id,
                comment=comment,
            )

        self._diagnoses.commit()

        return {
            "id": tracker.id,
            "diagnosis_id": tracker.diagnosis_id,
            "client_id": tracker.client_id,
            "scheduled_date": format_datetime(tracker.scheduled_date)
            if tracker.scheduled_date
            else None,
            "status": tracker.status,
            "follow_up_photos": tracker.follow_up_photos,
        }

    def get_user_diagnoses(
        self, user_id: int, page: int = 1, per_page: int = 20
    ) -> Dict[str, Any]:
        items, total = self._diagnoses.get_user_requests_with_diagnoses(
            user_id=user_id, page=page, per_page=per_page
        )

        for item in items:
            if "created_at" in item and item["created_at"]:
                if isinstance(item["created_at"], datetime):
                    item["created_at"] = format_datetime(item["created_at"])

            if "diagnosis" in item and item["diagnosis"]:
                if (
                    "created_at" in item["diagnosis"]
                    and item["diagnosis"]["created_at"]
                ):
                    if isinstance(item["diagnosis"]["created_at"], datetime):
                        item["diagnosis"]["created_at"] = format_datetime(
                            item["diagnosis"]["created_at"]
                        )

        total_pages = (total + per_page - 1) // per_page if total > 0 else 0

        return {
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        }

    def complete_tracker(
        self, tracker_id: int, user_id: int, rating: int = None, comment: str = None
    ) -> dict:
        user = self._diagnoses.get_user_by_id(user_id)

        tracker = RecoveryTracker.query.filter_by(id=tracker_id).first()
        if not tracker:
            raise ServiceError(code=ErrorCode.TRACKER_NOT_FOUND)

        diagnosis = Diagnosis.query.filter_by(id=tracker.diagnosis_id).first()
        if not diagnosis:
            raise ServiceError(code=ErrorCode.DIAGNOSIS_NOT_FOUND)

        request = Request.query.filter_by(id=diagnosis.request_id).first()
        if not request:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        accepted_response = ExpertResponse.query.filter_by(
            request_id=request.id, status=ResponseStatus.ACCEPTED
        ).first()

        is_client = request.client_id == user_id
        is_expert = (
            (accepted_response and accepted_response.expert_id == user_id)
            if accepted_response
            else False
        )
        is_admin = user.role == UserRole.ADMIN

        if is_client:
            return self._diagnoses.complete_tracker_by_client(
                tracker_id, user_id, rating, comment
            )
        elif is_expert or is_admin:
            if rating is not None:
                raise ServiceError(
                    code=ErrorCode.FORBIDDEN,
                    message="Только клиент может ставить оценку",
                )
            return self._diagnoses.complete_recovery_tracker(tracker_id, user_id)
        else:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN, message="Нет доступа к этому трекеру"
            )

    def _validate_request_access(self, request_id: int, user_id: int) -> Request:
        request_obj = self._requests.get_by_id(request_id)

        if not request_obj:
            raise ServiceError(
                code=ErrorCode.REQUEST_NOT_FOUND,
                message=f"Request {request_id} not found",
            )
        user = self._diagnoses.get_user_by_id(user_id)
        if user.role != UserRole.EXPERT:
            if request_obj.client_id != user_id:
                raise ServiceError(
                    code=ErrorCode.FORBIDDEN, message="Access denied to this request"
                )

        return request_obj

    def _save_training_examples_for_diagnosis(
        self,
        *,
        request_id: int,
        diagnosis_id: int,
        expert_id: int,
        expert_label: str,
    ) -> int:
        from app.models.ml_training_example import MlTrainingExample
        from app.models.request_photo import RequestPhoto

        saved = 0
        photos = RequestPhoto.query.filter_by(diagnostic_request_id=request_id).all()
        expert_label = (expert_label or "").strip()
        if not expert_label:
            return 0

        for photo in photos:
            predictions = photo.primary_diseases or []
            if not predictions:
                continue

            ai_items = []
            ai_labels = []
            for item in predictions:
                if isinstance(item, dict):
                    label = (item.get("disease") or item.get("label") or "").strip()
                    confidence = float(item.get("confidence", 0) or 0)
                    if label:
                        ai_items.append({"label": label, "confidence": confidence})
                        ai_labels.append(label)
                else:
                    label = str(item).strip()
                    if label:
                        ai_items.append({"label": label})
                        ai_labels.append(label)

            if not ai_labels:
                continue

            top_ai = ai_labels[0]
            exists = MlTrainingExample.query.filter_by(
                request_id=request_id,
                photo_id=photo.id,
                diagnosis_id=diagnosis_id,
            ).first()
            if exists:
                continue

            example = MlTrainingExample(
                request_id=request_id,
                photo_id=photo.id,
                diagnosis_id=diagnosis_id,
                expert_id=expert_id,
                image_url=photo.s3_url,
                ai_predictions=ai_items,
                ai_top_prediction=top_ai,
                expert_label=expert_label,
                was_corrected=top_ai.strip().lower() != expert_label.strip().lower(),
            )
            db.session.add(example)
            saved += 1

        return saved

    def send_diagnosis(
        self, expert_id: int, request_id: int, data: DiagnosisInput
    ) -> Diagnosis:
        request_obj = self._requests.get_by_id(request_id)
        if not request_obj:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        new_diagnosis = Diagnosis(
            request_id=request_id,
            expert_id=expert_id,
            diagnosis_text=data.diagnosis_text,
            treatment_text=data.treatment_text,
            treatment_plan=data.treatment_plan,
            prevention=data.prevention,
            recommendation=data.recommendation,
        )
        db.session.add(new_diagnosis)

        db.session.flush()

        tracker = RecoveryTracker(
            diagnosis_id=new_diagnosis.id,
            client_id=request_obj.client_id,
            status=TrackerStatus.PENDING,
        )
        db.session.add(tracker)

        request_obj.status = RequestStatus.DIAGNOSED

        notification = Notification(
            to_user_id=request_obj.client_id,
            from_user_id=expert_id,
            message=f"Диагноз для заявки #{request_id} готов! Диагноз: {new_diagnosis.diagnosis_text[:50]}",
            notification_type=NotificationType.IN_APP,
            is_read=False,
        )
        db.session.add(notification)
        db.session.flush()
        training_examples_saved = self._save_training_examples_for_diagnosis(
            request_id=request_id,
            diagnosis_id=new_diagnosis.id,
            expert_id=expert_id,
            expert_label=new_diagnosis.diagnosis_text,
        )
        from app.run import socketio

        try:
            socketio.emit(
                "new_notification",
                {
                    "id": notification.id,
                    "message": notification.message,
                    "type": "diagnosis_ready",
                    "request_id": request_id,
                    "created_at": notification.created_at.isoformat()
                    if notification.created_at
                    else None,
                },
                room=f"user_{request_obj.client_id}",
            )
            logger.info(
                f"WebSocket notification sent to user {request_obj.client_id} for diagnosis ready"
            )
        except Exception as e:
            logger.error(f"Failed to send WebSocket notification: {e}")

        db.session.commit()
        logger.info(
            "Diagnosis %s saved with %s ML training examples",
            new_diagnosis.id,
            training_examples_saved,
        )
        return new_diagnosis

    def comment_tracker(
        self, tracker_id: int, user_id: int, rating: int = None, comment: str = None
    ) -> dict:
        from app.models.expert_rating import ExpertRating

        tracker = RecoveryTracker.query.filter_by(id=tracker_id).first()
        if not tracker:
            raise ServiceError(code=ErrorCode.TRACKER_NOT_FOUND)

        diagnosis = Diagnosis.query.filter_by(id=tracker.diagnosis_id).first()
        if not diagnosis:
            raise ServiceError(code=ErrorCode.DIAGNOSIS_NOT_FOUND)

        request = Request.query.filter_by(id=diagnosis.request_id).first()
        if not request:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        if request.client_id != user_id:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN, message="Only user can leave a request"
            )

        if tracker.status != "completed":
            raise ServiceError(
                code=ErrorCode.TRACKER_NOT_COMPLETED,
                message="status of tracker not completed",
            )

        existing_rating = ExpertRating.query.filter_by(request_id=request.id).first()
        if existing_rating:
            raise ServiceError(
                code=ErrorCode.RATING_ALREADY_EXISTS,
                message="You have already left a request",
            )

        if rating is None:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR, message="Rating required"
            )

        if rating < 1 or rating > 5:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="The rating must be from 1 to 5",
            )

        expert_rating = ExpertRating(
            client_id=user_id,
            expert_id=request.expert_id,
            request_id=request.id,
            tracker_id=tracker_id,
            rating=rating,
            comment=comment,
            created_at=datetime.utcnow(),
        )
        db.session.add(expert_rating)
        db.session.commit()

        return {"message": "Feedback left!", "rating": expert_rating.to_dict()}

    def download_diagnosis_pdf(self, request_id):
        from flask import send_file

        from app.diagnoses.pdf_service import DiagnosisPDFService
        from app.models.diagnosis import Diagnosis
        from app.models.request import Request
        from app.models.user import User

        diagnosis = Diagnosis.query.filter_by(request_id=request_id).first()
        if not diagnosis:
            return {"error": "Диагноз не найден"}, 404

        request_obj = Request.query.get(request_id)
        if not request_obj:
            return {"error": "Заявка не найдена"}, 404

        expert = User.query.get(diagnosis.expert_id)

        diagnosis_data = {
            "request_id": request_id,
            "diagnosis_id": diagnosis.id,
            "diagnosis_text": diagnosis.diagnosis_text,
            "treatment_text": diagnosis.treatment_text,
            "treatment_plan": diagnosis.treatment_plan,
            "prevention": diagnosis.prevention,
            "recommendation": diagnosis.recommendation,
            "expert_name": expert.username if expert else "Эксперт",
            "created_at": diagnosis.created_at.strftime("%d.%m.%Y в %H:%M"),
        }

        pdf_buffer = DiagnosisPDFService.generate_diagnosis_report(diagnosis_data)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"diagnosis_request_{request_id}_{diagnosis.created_at.strftime('%Y%m%d')}.pdf",
        )
