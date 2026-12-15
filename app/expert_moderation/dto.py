from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from flask import Request


class ApplyExpertDTO(BaseModel):
    """Заявка на статус эксперта: сопроводительное обязательно."""
    model_config = ConfigDict(str_strip_whitespace=True)

    note: str = Field(..., min_length=30, max_length=1000)

    @classmethod
    def from_request(cls, req: Request):
        data = req.get_json(silent=True) or {}
        return cls(**data)


class ModerationActionDTO(BaseModel):
    status: str = Field(..., pattern=r'^(approve|approved|declined)$')
    reason: Optional[str] = Field(None, max_length=500)

    @classmethod
    def from_request(cls, req: Request):
        data = req.get_json() or {}
        return cls(**data)
