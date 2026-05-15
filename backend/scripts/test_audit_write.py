"""
DEV-ONLY diagnostic helper.

This script performs ad hoc local writes and is not part of the canonical
deployment, migration, smoke, or readiness verification path.
"""

import os
import sys

# Ensure backend package is on sys.path when running this script directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.repositories.user_repository import UserRepository
from app.services.patient_service import PatientService
from app.schemas.patient import PatientCreate
from app.models import AuditLog, UserRole


def main():
    db = SessionLocal()
    try:
        # Create or get a throwaway local test user.
        email = "audit_test@example.com"
        user = UserRepository.get_by_email(db, email)
        if not user:
            user = UserRepository.create(
                db,
                email=email,
                username="audit_test",
                hashed_password="fakehash",
                full_name="Audit Test",
                role=UserRole.DOCTOR,
            )

        current_user = {"user_id": user.id, "roles": []}

        # create a patient which should trigger an audit log
        p = PatientCreate(first_name="Audit", last_name="User")
        patient = PatientService.create_patient(db, current_user, p)
        print(f"Created patient id={patient.id}")

        # query audit logs for that patient
        logs = db.query(AuditLog).filter(AuditLog.entity_type == "patient", AuditLog.entity_id == patient.id).all()
        print(f"Found {len(logs)} audit log(s) for patient {patient.id}")
        for l in logs:
            print(l.id, l.user_id, l.action, l.entity_type, l.entity_id, l.timestamp)
    finally:
        db.close()


if __name__ == "__main__":
    main()
