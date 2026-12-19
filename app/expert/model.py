from pydantic import BaseModel


class RequestResponseSchema(BaseModel):
    id: int | None = None
    description: str | None = None
    care_conditions: dict | None = None
    class Config:
        from_attributes = True


class RequestListSchema(BaseModel):
    items: list
    total: int
    page: int

