from datetime import datetime
from typing import List, Optional, Tuple

from app import db
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.models import (
    Diagnosis,
    ExpertResponse,
    RecoveryTracker,
    Request,
    TreatmentHistory,
    User,
)
from app.requests.enums.statuses import ResponseStatus


def get_current_user_id():
    from flask_jwt_extended import get_jwt_identity

    return int(get_jwt_identity())


class DiagnosisRepository:
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        return User.query.get(user_id)

    def get_diagnosis_by_request_id(self, request_id: int) -> Optional[Diagnosis]:
        return Diagnosis.query.filter_by(request_id=request_id).first()

    def get_recovery_tracker_by_diagnosis_id(
        self, diagnosis_id: int
    ) -> Optional[RecoveryTracker]:
        return RecoveryTracker.query.filter_by(diagnosis_id=diagnosis_id).first()

    def create_recovery_tracker(
        self, diagnosis_id: int, client_id: int, scheduled_date, photos: List[str]
    ) -> RecoveryTracker:
        tracker = RecoveryTracker(
            diagnosis_id=diagnosis_id,
            client_id=client_id,
            scheduled_date=scheduled_date,
            status="pending",
            follow_up_photos=photos,
        )
        db.session.add(tracker)
        return tracker

    def update_recovery_tracker(
        self, tracker: RecoveryTracker, photos: List[str], scheduled_date
    ) -> RecoveryTracker:
        existing_photos = tracker.follow_up_photos or []
        tracker.follow_up_photos = existing_photos + photos
        tracker.scheduled_date = scheduled_date
        tracker.status = "pending"
        tracker.updated_at = datetime.utcnow()
        return tracker

    def create_treatment_history(
        self, diagnosis_id: int, client_id: int, tracker_id: int, comment: str
    ) -> TreatmentHistory:
        history = TreatmentHistory(
            diagnosis_id=diagnosis_id,
            client_id=client_id,
            tracker_id=tracker_id,
            comment=comment,
        )
        db.session.add(history)
        return history

    def commit(self):
        db.session.commit()

    def get_user_requests_with_diagnoses(
        self, user_id: int, page: int = 1, per_page: int = 20
    ) -> Tuple[List[dict], int]:
        query = (
            db.session.query(
                Request.id,
                Request.description,
                Request.status,
                Request.created_at,
                Diagnosis.id.label("diagnosis_id"),
                Diagnosis.diagnosis_text,
                Diagnosis.created_at.label("diagnosis_created_at"),
                Diagnosis.expert_id,
            )
            .outerjoin(Diagnosis, Diagnosis.request_id == Request.id)
            .filter(Request.client_id == user_id)
            .order_by(Request.created_at.desc())
        )

        total = query.count()
        results = query.offset((page - 1) * per_page).limit(per_page).all()

        items = []
        for row in results:
            item = {
                "request_id": row.id,
                "description": row.description,
                "status": row.status.value
                if hasattr(row.status, "value")
                else row.status,
                "created_at": row.created_at.isoformat(),
                "diagnosis": None,
            }

            if row.diagnosis_id:
                item["diagnosis"] = {
                    "id": row.diagnosis_id,
                    "diagnosis_text": row.diagnosis_text,
                    "created_at": row.diagnosis_created_at.isoformat(),
                    "expert_id": row.expert_id,
                }

            items.append(item)

        return items, total

    def complete_recovery_tracker(self, tracker_id: int, user_id: int) -> dict:
        from app.models import RecoveryTracker

        tracker = RecoveryTracker.query.filter_by(id=tracker_id).first()

        if not tracker:
            raise ServiceError(code=ErrorCode.TRACKER_NOT_FOUND)

        diagnosis = Diagnosis.query.filter_by(id=tracker.diagnosis_id).first()
        if diagnosis.client_id != user_id:
            raise ServiceError(code=ErrorCode.FORBIDDEN)

        request = Request.query.filter_by(id=diagnosis.request_id).first()

        if request.expert_id != user_id:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN,
                message="Только назначенный эксперт может завершить трекер",
            )

        tracker.status = "completed"
        tracker.updated_at = datetime.utcnow()
        db.session.commit()

        return {
            "id": tracker.id,
            "status": tracker.status,
            "completed_at": tracker.updated_at.isoformat(),
        }

    def complete_tracker_by_client(
        self, tracker_id: int, user_id: int, rating: int, comment: str = None
    ) -> dict:
        """Завершение трекера клиентом + оценка эксперта"""
        from app.models.expert_rating import ExpertRating
        from app.requests.enums.statuses import RequestStatus

        tracker = RecoveryTracker.query.filter_by(id=tracker_id).first()
        if not tracker:
            raise ServiceError(code=ErrorCode.TRACKER_NOT_FOUND)

        diagnosis = Diagnosis.query.filter_by(id=tracker.diagnosis_id).first()
        if not diagnosis:
            raise ServiceError(code=ErrorCode.DIAGNOSIS_NOT_FOUND)

        request = Request.query.filter_by(id=diagnosis.request_id).first()

        if request.client_id != user_id:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN,
                message="Только клиент может завершить трекер с оценкой",
            )

        if tracker.status == "completed":
            raise ServiceError(
                code=ErrorCode.TRACKER_ALREADY_COMPLETED, message="Трекер уже завершён"
            )

        accepted_response = ExpertResponse.query.filter_by(
            request_id=request.id, status=ResponseStatus.ACCEPTED
        ).first()

        existing_rating = ExpertRating.query.filter_by(request_id=request.id).first()
        if existing_rating:
            raise ServiceError(
                code=ErrorCode.RATING_ALREADY_EXISTS,
                message="Вы уже оценили этого эксперта",
            )

        tracker.status = "completed"
        tracker.updated_at = datetime.utcnow()

        tracker.status = "completed"
        tracker.updated_at = datetime.utcnow()

        request.status = RequestStatus.CLOSED

        expert_rating = ExpertRating(
            client_id=user_id,
            expert_id=accepted_response.expert_id,
            request_id=request.id,
            rating=rating,
            comment=comment,
            created_at=datetime.utcnow(),
        )
        db.session.add(expert_rating)
        db.session.commit()

        return {
            "id": tracker.id,
            "status": tracker.status,
            "completed_at": tracker.updated_at.isoformat(),
            "rating": {
                "rating": rating,
                "comment": comment,
                "created_at": expert_rating.created_at.isoformat(),
            },
        }
