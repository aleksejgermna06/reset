from flask_restx import Namespace, fields
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, Dict, Any, List

requests_ns = Namespace("requests", description="Заявки на диагностику")


class PhotoSchema(BaseModel):
    id: int
    diagnostic_request_id: int
    s3_url: str
    thumbnail_url: Optional[str]
    is_main: bool
    uploaded_at: datetime
    ml_status: str
    primary_diseases: Optional[List[str]] = None
    analysis_report: Optional[str]

    class Config:
        from_attributes = True


class RequestResponseSchema(BaseModel):
    id: int
    client_id: int
    description: Optional[str] = None
    care_conditions: Optional[Dict[str, Any]] = None
    status: str
    created_at: datetime
    updated_at: datetime
    photos: List[PhotoSchema] = []

    model_config = ConfigDict(
        from_attributes=True,
        json_encoders={
            datetime: lambda v: v.isoformat() #TEST
        }
    )


class RequestListSchema(BaseModel):
    items: List[RequestResponseSchema]
    total: int
    page: int
    per_page: int = 20

    @property
    def total_pages(self) -> int:
        return (self.total + self.per_page - 1) // self.per_page if self.total > 0 else 0


create_request_body = requests_ns.model(
    "CreateRequest",
    {
        "description": fields.String(required=False, description="Описание симптомов"),
        "care_conditions": fields.Raw(required=False, description="Условия ухода (свет, полив, грунт)"),
        "photos": fields.List(fields.Raw, required=False, description="Список фото"),
    }
)

photo_swagger_model = requests_ns.model(
    "Photo",
    {
        "id": fields.Integer(readonly=True),
        "diagnostic_request_id": fields.Integer(),
        "original_url": fields.String(),
        "analyzed_url": fields.String(),
        "analysis_status": fields.String(),
        "analysis_result": fields.Raw(),
        "created_at": fields.DateTime(),
        "updated_at": fields.DateTime(),
    }
)

request_swagger_model = requests_ns.model(
    "Request",
    {
        "id": fields.Integer(readonly=True),
        "client_id": fields.Integer(),
        "description": fields.String(),
        "care_conditions": fields.Raw(),
        "status": fields.String(),
        "created_at": fields.DateTime(),
        "updated_at": fields.DateTime(),
        "photos": fields.List(fields.Nested(photo_swagger_model)),
    }
)