from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class CreateRequestJsonBody(BaseModel):
    description: Optional[str] = None
    care_conditions: Optional[Union[Dict[str, Any], str, List[Any]]] = None
    photos: Optional[List[Dict[str, Any]]] = Field(default=None)
