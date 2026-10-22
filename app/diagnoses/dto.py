from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.models import Diagnosis, RecoveryTracker


class DiagnosisResponseDTO(BaseModel):
    id: int
    request_id: int
    expert_id: int
    diagnosis_text: str
    treatment_text: Optional[str] = None
    treatment_plan: str
    prevention: Optional[str] = None
    recommendation: Optional[str] = None
    created_at: datetime
    expert_name: Optional[str] = None
    expert_avatar: Optional[str] = None

    @classmethod
    def from_orm(cls, diagnosis: Diagnosis):
        return cls(
            id=diagnosis.id,
            request_id=diagnosis.request_id,
            expert_id=diagnosis.expert_id,
            diagnosis_text=diagnosis.diagnosis_text,
            treatment_text=diagnosis.treatment_text,
            treatment_plan=diagnosis.treatment_plan,
            prevention=diagnosis.prevention,
            recommendation=diagnosis.recommendation,
            created_at=diagnosis.created_at,
            expert_name=diagnosis.expert.username if diagnosis.expert else None,
            expert_avatar=diagnosis.expert.avatar if diagnosis.expert else None,
        )


class RecoveryTrackerResponseDTO(BaseModel):
    id: int
    diagnosis_id: int
    client_id: int
    scheduled_date: datetime
    status: str
    follow_up_photos: List[str]
    days_until_next_checkup: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @classmethod
    def from_orm(cls, tracker: RecoveryTracker):
        days_until = None
        if tracker.scheduled_date and tracker.status == "pending":
            days_until = max(0, (tracker.scheduled_date - datetime.utcnow()).days)

        return cls(
            id=tracker.id,
            diagnosis_id=tracker.diagnosis_id,
            client_id=tracker.client_id,
            scheduled_date=tracker.scheduled_date,
            status=tracker.status,
            follow_up_photos=tracker.follow_up_photos or [],
            days_until_next_checkup=days_until,
            created_at=getattr(tracker, "created_at", None),
            updated_at=getattr(tracker, "updated_at", None),
        )


class RequestDetailsDTO(BaseModel):
    id: int
    description: str
    care_conditions: Optional[dict] = None
    status: str
    created_at: datetime
    diagnosis: Optional[DiagnosisResponseDTO] = None
    recovery_tracker: Optional[RecoveryTrackerResponseDTO] = None

    @classmethod
    def from_orm(cls, request_obj, diagnosis=None, tracker=None):
        return cls(
            id=request_obj.id,
            description=request_obj.description,
            care_conditions=request_obj.care_conditions,
            status=request_obj.status.value
            if hasattr(request_obj.status, "value")
            else request_obj.status,
            created_at=request_obj.created_at,
            diagnosis=DiagnosisResponseDTO.from_orm(diagnosis) if diagnosis else None,
            recovery_tracker=RecoveryTrackerResponseDTO.from_orm(tracker)
            if tracker
            else None,
        )


class CreateRatingRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="Оценка от 1 до 5")
    comment: str | None = Field(
        None, max_length=500, description="Комментарий к оценке"
    )

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v: int) -> int:
        if v < 1 or v > 5:
            raise ValueError("Rating must be between 1 and 5")
        return v
