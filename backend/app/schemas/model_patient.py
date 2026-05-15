from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ModelSchemaOut(BaseModel):
    version: str
    cancer_types: dict[str, Any]


class ModelCancerTypesOut(BaseModel):
    cancer_types: list[str]


class ModelPatientCreate(BaseModel):
    cancer_type: str
    clinical: dict[str, Any]
    immune: dict[str, Any] = Field(default_factory=dict)
    genes: dict[str, Any] = Field(default_factory=dict)
    msi: dict[str, Any] = Field(default_factory=dict)
    model_config = {"extra": "forbid"}


class ModelPatientUpdate(BaseModel):
    clinical: dict[str, Any] | None = None
    immune: dict[str, Any] | None = None
    genes: dict[str, Any] | None = None
    msi: dict[str, Any] | None = None
    model_config = {"extra": "forbid"}


class ModelPatientOut(BaseModel):
    id: int
    owner_user_id: int
    cancer_type: str
    clinical: dict[str, Any]
    features: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DrugResultOut(BaseModel):
    drug: str
    response_probability: float
    missing_required_features: list[str]


class ModelPredictionCreate(BaseModel):
    model_patient_id: int
    drugs: list[str] | None = None
    model_config = {"extra": "forbid"}


class ModelPredictionOut(BaseModel):
    id: int
    model_patient_id: int
    cancer_type: str
    model_version: str
    per_drug: list[DrugResultOut]
    requested_drugs: list[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, protected_namespaces=())


class ModelPredictionListItem(BaseModel):
    id: int
    model_patient_id: int
    cancer_type: str
    model_version: str
    requested_drugs: list[str]
    per_drug: list[DrugResultOut]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, protected_namespaces=())
