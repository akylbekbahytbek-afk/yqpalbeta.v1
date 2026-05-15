from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TherapyCreate(BaseModel):
    name: str
    cancer_type_scope: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = True


class TherapyUpdate(BaseModel):
    name: Optional[str] = None
    cancer_type_scope: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class TherapyResponse(BaseModel):
    id: int
    name: str
    cancer_type_scope: Optional[str]
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
