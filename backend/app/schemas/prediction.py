from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PredictionCreate(BaseModel):
    patient_id: int
    therapy_scheme_id: int


class PredictionListItem(BaseModel):
    id: int
    patient_id: int
    therapy_scheme_id: int
    status: str
    created_at: datetime
    response_prob: Optional[float] = None
    response_prob_calibrated: Optional[float] = None
    model_version: Optional[str] = None

    model_config = ConfigDict(protected_namespaces=())


class PredictionOut(BaseModel):
    id: int
    patient_id: int
    therapy_scheme_id: int
    requested_by_user_id: Optional[int] = None
    status: str
    error_message: Optional[str] = None
    response_prob: Optional[float] = None
    response_prob_calibrated: Optional[float] = None
    model_version: Optional[str] = None
    feature_snapshot_json: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(protected_namespaces=())
