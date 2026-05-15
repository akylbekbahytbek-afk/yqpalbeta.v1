from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.patient_repository import PatientRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.user_repository import UserRepository
from app.models import Patient
from app.core.logging import logger


class PatientService:
    @staticmethod
    def _is_admin(current_user: dict) -> bool:
        return "admin" in (current_user.get("roles") or [])

    @staticmethod
    def _is_doctor(current_user: dict) -> bool:
        return current_user.get("user_role") == "doctor"

    @staticmethod
    def _is_director(current_user: dict) -> bool:
        return current_user.get("user_role") == "director"

    @staticmethod
    def _check_ownership_or_admin(db: Session, current_user: dict, patient: Patient):
        if patient is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
        if PatientService._is_admin(current_user):
            return True
        if patient.owner_user_id != current_user.get("user_id"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return True

    @staticmethod
    def create_patient(db: Session, current_user: dict, patient_data, request_ip: str | None = None) -> Patient:
        # Directors cannot create patients
        if PatientService._is_director(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Directors cannot create patients. Only doctors can create patients."
            )
        
        owner_id = current_user.get("user_id")
        patient = PatientRepository.create_patient(
            db=db,
            owner_user_id=owner_id,
            first_name=patient_data.first_name,
            last_name=patient_data.last_name,
            dob=patient_data.dob,
            gender=patient_data.gender,
            external_id=patient_data.external_id,
        )

        # optional clinical profile
        if getattr(patient_data, "clinical_profile", None):
            cp = patient_data.clinical_profile
            PatientRepository.create_clinical_profile(db, patient.id, cp.bmi, cp.symptoms, cp.notes)

        logger.info(f"Patient created by user {owner_id}: patient_id={patient.id}")
        try:
            AuditRepository.create_audit(
                db,
                owner_id,
                "patient_created",
                "patient",
                patient.id,
                ip=request_ip,
            )
        except Exception:
            logger.exception("Failed to write audit log for create_patient")
        return patient

    @staticmethod
    def get_patient(db: Session, current_user: dict, patient_id: int) -> Patient:
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        return patient

    @staticmethod
    def list_patients(db: Session, current_user: dict):
        is_admin = PatientService._is_admin(current_user)
        return PatientRepository.list_patients_for_user(db, current_user.get("user_id"), is_admin=is_admin)

    @staticmethod
    def update_patient(db: Session, current_user: dict, patient_id: int, updates: dict, request_ip: str | None = None) -> Patient:
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        updated = PatientRepository.update_patient(db, patient, updates)
        logger.info(f"Patient updated by user {current_user.get('user_id')}: patient_id={patient_id}")
        try:
            AuditRepository.create_audit(
                db,
                current_user.get("user_id"),
                "patient_updated",
                "patient",
                patient_id,
                ip=request_ip,
            )
        except Exception:
            logger.exception("Failed to write audit log for update_patient")
        return updated

    @staticmethod
    def delete_patient(db: Session, current_user: dict, patient_id: int):
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        PatientRepository.delete_patient(db, patient)
        logger.info(f"Patient deleted by user {current_user.get('user_id')}: patient_id={patient_id}")
        try:
            AuditRepository.create_audit(db, current_user.get("user_id"), "delete", "patient", patient_id)
        except Exception:
            logger.exception("Failed to write audit log for delete_patient")
        return True

    @staticmethod
    def add_lab(db: Session, current_user: dict, patient_id: int, lab_data):
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        lab = PatientRepository.add_lab_result(db, patient_id, lab_data.test_name, lab_data.result_value, lab_data.unit, lab_data.collected_at)
        logger.info(f"Lab added by user {current_user.get('user_id')}: patient_id={patient_id}, lab_id={lab.id}")
        return lab

    @staticmethod
    def list_labs(db: Session, current_user: dict, patient_id: int):
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        return PatientRepository.list_lab_results(db, patient_id)

    @staticmethod
    def add_marker(db: Session, current_user: dict, patient_id: int, marker_data):
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        m = PatientRepository.add_marker(db, patient_id, marker_data.marker_name, marker_data.detected, marker_data.value, marker_data.method)
        logger.info(f"Marker added by user {current_user.get('user_id')}: patient_id={patient_id}, marker_id={m.id}")
        return m

    @staticmethod
    def list_markers(db: Session, current_user: dict, patient_id: int):
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        return PatientRepository.list_markers(db, patient_id)

    @staticmethod
    def upsert_clinical_profile(db: Session, current_user: dict, patient_id: int, profile_updates):
        patient = PatientRepository.get_patient(db, patient_id)
        PatientService._check_ownership_or_admin(db, current_user, patient)
        profile = PatientRepository.upsert_clinical_profile(
            db,
            patient_id,
            profile_updates.model_dump(exclude_unset=True),
        )
        logger.info(f"Clinical profile upserted by user {current_user.get('user_id')}: patient_id={patient_id}, profile_id={profile.id}")
        return profile
