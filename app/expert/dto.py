from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class DiagnosisInput(BaseModel):
    diagnosis_text: str
    treatment_plan: str
    prevention: str | None = None
    recommendation: str | None = None
    treatment_text: str = None

    @classmethod
    def from_request(cls, req):
        return cls.model_validate(req.get_json() or {})


from pydantic import BaseModel, Field
from flask import request


class PaginationQuery(BaseModel):
    page: int = Field(1, ge=1, description="Номер страницы")
    per_page: int = Field(10, ge=1, le=100, description="Элементов на странице")

    @classmethod
    def from_request(cls, req):
        return cls(
            page=int(req.args.get('page', 1)),
            per_page=int(req.args.get('per_page', 10))
        )


class TreatmentUpdateInput(BaseModel):
    comment: str
    update_plan: Optional[str] = None

    @classmethod
    def from_request(cls, req):
        data = req.get_json() or {}
        return cls(**data)

class ExpertOrderResponse(BaseModel):
    id: int
    description: str
    care_conditions: Optional[dict] = None
    status: str
    created_at: datetime
    client_name: Optional[str] = None
    client_avatar: Optional[str] = None
    diagnosis: Optional[dict] = None
    response_status: str
    price: float


class ExpertOrdersListResponse(BaseModel):
    items: List[ExpertOrderResponse]
    total: int
    page: int
    per_page: int
    total_pages: int