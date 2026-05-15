import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.base import Base
from app.models.user import User
from app.models import UserRole
from app.models.patient import Patient
from app.repositories.user_repository import UserRepository
from app.repositories.patient_repository import PatientRepository
from app.services.patient_service import PatientService
from fastapi import HTTPException


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    # create tables
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_user_cannot_access_other_patient(db_session):
    # create two users
    u1 = UserRepository.create(db_session, email="u1@example.com", username="u1", hashed_password="x", role=UserRole.DOCTOR)
    u2 = UserRepository.create(db_session, email="u2@example.com", username="u2", hashed_password="x", role=UserRole.DOCTOR)

    # create patient for u1
    p = PatientRepository.create_patient(db_session, owner_user_id=u1.id, first_name="John", last_name="Doe")

    # try to access as u2
    current_user = {"user_id": u2.id, "roles": []}
    with pytest.raises(HTTPException) as exc:
        PatientService.get_patient(db_session, current_user, p.id)
    assert exc.value.status_code == 403


def test_admin_can_access_any_patient(db_session):
    u1 = UserRepository.create(db_session, email="u1a@example.com", username="u1a", hashed_password="x", role=UserRole.DOCTOR)
    admin = UserRepository.create(db_session, email="admin@example.com", username="admin", hashed_password="x", role=UserRole.DOCTOR)

    p = PatientRepository.create_patient(db_session, owner_user_id=u1.id, first_name="Alice")

    current_user = {"user_id": admin.id, "roles": ["admin"]}
    patient = PatientService.get_patient(db_session, current_user, p.id)
    assert patient.id == p.id
