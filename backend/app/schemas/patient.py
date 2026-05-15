from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime


class ClinicalProfileCreate(BaseModel):
    bmi: Optional[str] = None
    symptoms: Optional[str] = None
    notes: Optional[str] = None


class ClinicalProfileUpdate(BaseModel):
    bmi: Optional[str] = None
    symptoms: Optional[str] = None
    notes: Optional[str] = None


class ClinicalProfileResponse(BaseModel):
    id: int
    patient_id: int
    bmi: Optional[str] = None
    symptoms: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LabResultCreate(BaseModel):
    test_name: str
    result_value: Optional[str] = None
    unit: Optional[str] = None
    collected_at: Optional[datetime] = None


class LabResultResponse(BaseModel):
    id: int
    patient_id: int
    test_name: str
    result_value: Optional[str] = None
    unit: Optional[str] = None
    collected_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MarkerCreate(BaseModel):
    marker_name: str
    detected: Optional[bool] = False
    value: Optional[str] = None
    method: Optional[str] = None


class MarkerResponse(BaseModel):
    id: int
    patient_id: int
    marker_name: str
    detected: bool
    value: Optional[str] = None
    method: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PatientCreate(BaseModel):
    first_name: str
    last_name: Optional[str] = None
    dob: Optional[date] = None
    gender: Optional[str] = None
    external_id: Optional[str] = None
    clinical_profile: Optional[ClinicalProfileCreate] = None


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    dob: Optional[date] = None
    gender: Optional[str] = None
    external_id: Optional[str] = None


class PatientResponse(BaseModel):
    id: int
    owner_user_id: int
    first_name: str
    last_name: Optional[str]
    dob: Optional[date]
    gender: Optional[str]
    external_id: Optional[str]
    clinical_profile: Optional[ClinicalProfileResponse] = None
    lab_results: List[LabResultResponse] = []
    molecular_markers: List[MarkerResponse] = []
    created_at: datetime

    model_config = {"from_attributes": True}
