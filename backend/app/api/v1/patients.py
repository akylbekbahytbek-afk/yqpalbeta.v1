"""Legacy clinical flow. Use /api/v1/model-patients and /api/v1/model-predictions."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.patient import (
    PatientCreate,
    PatientResponse,
    PatientUpdate,
    ClinicalProfileUpdate,
    ClinicalProfileResponse,
    LabResultCreate,
    LabResultResponse,
    MarkerCreate,
    MarkerResponse,
)
from app.services.patient_service import PatientService

router = APIRouter(prefix="/patients", tags=["patients"], deprecated=True)


@router.post("", response_model=PatientResponse)
def create_patient(
    patient_data: PatientCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    request_ip = request.client.host if request.client else None
    patient = PatientService.create_patient(db, current_user, patient_data, request_ip=request_ip)
    return PatientResponse.model_validate(patient)


@router.get("", response_model=List[PatientResponse])
def list_patients(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    patients = PatientService.list_patients(db, current_user)
    return [PatientResponse.model_validate(p) for p in patients]


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    patient = PatientService.get_patient(db, current_user, patient_id)
    return PatientResponse.model_validate(patient)


@router.patch("/{patient_id}", response_model=PatientResponse)
def patch_patient(
    patient_id: int,
    updates: PatientUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    request_ip = request.client.host if request.client else None
    updated = PatientService.update_patient(
        db,
        current_user,
        patient_id,
        updates.model_dump(exclude_unset=True),
        request_ip=request_ip,
    )
    return PatientResponse.model_validate(updated)


@router.delete("/{patient_id}")
def delete_patient(patient_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    PatientService.delete_patient(db, current_user, patient_id)
    return {"message": "Patient deleted"}


@router.patch("/{patient_id}/clinical-profile", response_model=ClinicalProfileResponse)
def patch_clinical_profile(
    patient_id: int,
    updates: ClinicalProfileUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    profile = PatientService.upsert_clinical_profile(db, current_user, patient_id, updates)
    return ClinicalProfileResponse.model_validate(profile)


@router.post("/{patient_id}/labs", response_model=LabResultResponse)
def add_lab(patient_id: int, lab: LabResultCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    created = PatientService.add_lab(db, current_user, patient_id, lab)
    return LabResultResponse.model_validate(created)


@router.get("/{patient_id}/labs", response_model=List[LabResultResponse])
def list_labs(patient_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    labs = PatientService.list_labs(db, current_user, patient_id)
    return [LabResultResponse.model_validate(l) for l in labs]


@router.post("/{patient_id}/markers", response_model=MarkerResponse)
def add_marker(patient_id: int, marker: MarkerCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    m = PatientService.add_marker(db, current_user, patient_id, marker)
    return MarkerResponse.model_validate(m)


@router.get("/{patient_id}/markers", response_model=List[MarkerResponse])
def list_markers(patient_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    markers = PatientService.list_markers(db, current_user, patient_id)
    return [MarkerResponse.model_validate(m) for m in markers]
