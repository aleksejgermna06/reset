from pydantic import BaseModel, Field
from typing import Optional
from flask import Request

class ModerationActionDTO(BaseModel):
    status: str = Field(..., pattern=r'^(approve|declined)$')
    reason: Optional[str] = Field(None, max_length=500)

    @classmethod
    def from_request(cls, req: Request):
        data = req.get_json() or {}
        return cls(**data)
