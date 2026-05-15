from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Patient, ClinicalProfile, LabResult, MolecularMarker


class PatientRepository:
    @staticmethod
    def create_patient(db: Session, owner_user_id: int, first_name: str, last_name: str = None, dob=None, gender: str = None, external_id: str = None) -> Patient:
        patient = Patient(
            owner_user_id=owner_user_id,
            first_name=first_name,
            last_name=last_name,
            dob=dob,
            gender=gender,
            external_id=external_id
        )
        db.add(patient)
        db.commit()
        db.refresh(patient)
        return patient

    @staticmethod
    def get_patient(db: Session, patient_id: int) -> Patient | None:
        return db.query(Patient).filter(Patient.id == patient_id).first()

    @staticmethod
    def list_patients_for_user(db: Session, user_id: int, is_admin: bool = False):
        if is_admin:
            return db.query(Patient).all()
        return db.query(Patient).filter(Patient.owner_user_id == user_id).all()

    @staticmethod
    def update_patient(db: Session, patient: Patient, updates: dict) -> Patient:
        for k, v in updates.items():
            if hasattr(patient, k) and v is not None:
                setattr(patient, k, v)
        db.add(patient)
        db.commit()
        db.refresh(patient)
        return patient

    @staticmethod
    def delete_patient(db: Session, patient: Patient):
        db.delete(patient)
        db.commit()

    @staticmethod
    def create_clinical_profile(db: Session, patient_id: int, bmi: str = None, symptoms: str = None, notes: str = None) -> ClinicalProfile:
        profile = ClinicalProfile(patient_id=patient_id, bmi=bmi, symptoms=symptoms, notes=notes)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile

    @staticmethod
    def upsert_clinical_profile(db: Session, patient_id: int, updates: dict) -> ClinicalProfile:
        profile = db.query(ClinicalProfile).filter(ClinicalProfile.patient_id == patient_id).first()
        if profile is None:
            profile = ClinicalProfile(
                patient_id=patient_id,
                bmi=updates.get("bmi"),
                symptoms=updates.get("symptoms"),
                notes=updates.get("notes"),
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)
            return profile

        for k, v in updates.items():
            if hasattr(profile, k):
                setattr(profile, k, v)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile

    @staticmethod
    def add_lab_result(db: Session, patient_id: int, test_name: str, result_value: str = None, unit: str = None, collected_at=None) -> LabResult:
        lab = LabResult(patient_id=patient_id, test_name=test_name, result_value=result_value, unit=unit, collected_at=collected_at)
        db.add(lab)
        db.commit()
        db.refresh(lab)
        return lab

    @staticmethod
    def list_lab_results(db: Session, patient_id: int):
        return db.query(LabResult).filter(LabResult.patient_id == patient_id).all()

    @staticmethod
    def add_marker(db: Session, patient_id: int, marker_name: str, detected: bool = False, value: str = None, method: str = None) -> MolecularMarker:
        m = MolecularMarker(patient_id=patient_id, marker_name=marker_name, detected=detected, value=value, method=method)
        db.add(m)
        db.commit()
        db.refresh(m)
        return m

    @staticmethod
    def list_markers(db: Session, patient_id: int):
        return db.query(MolecularMarker).filter(MolecularMarker.patient_id == patient_id).all()
