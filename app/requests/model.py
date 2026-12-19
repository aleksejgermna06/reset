from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, field_validator


class CreateRequestJsonBody(BaseModel):
    description: Optional[str] = None
    care_conditions: Optional[Union[Dict[str, Any], str, List[Any]]] = None
    photos: Optional[List[Dict[str, Any]]] = Field(default=None)


class PhotoSchema(BaseModel):
    id: int
    url: str

    class Config:
        from_attributes = True


class RequestResponseSchema(BaseModel):
    id: int
    description: str
    status: str
    photos: List[PhotoSchema] = []

    @field_validator("status", mode="before")
    @classmethod
    def status_as_str(cls, v: Any) -> str:
        if hasattr(v, "value"):
            return str(v.value)
        return str(v)

    class Config:
        from_attributes = True


class RequestListSchema(BaseModel):
    items: List[RequestResponseSchema]
    total: int
    page: int


class ExpertResponseSchema(BaseModel):
    id: int
    expert_user_id: int
    request_id: int
    cover_letter: str
    price: float
    status: str
    expert_name: Optional[str] = None

    @field_validator("price", mode="before")
    @classmethod
    def price_as_float(cls, v: Any) -> float:
        return float(v)

    @field_validator("status", mode="before")
    @classmethod
    def status_as_str(cls, v: Any) -> str:
        if hasattr(v, "value"):
            return str(v.value)
        return str(v)


class ExpertResponseListSchema(BaseModel):
    status: str = "ok"
    request_id: int
    responses: List[ExpertResponseSchema]

    class Config:
        from_attributes = True


class RequestModel(BaseModel):
    user_id: int
    description: Optional[str]
    care_conditions: Optional[dict]
    files: Optional[dict]
    json_payload: Optional[List]
