import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.base import Base
from app.models.user import User
from app.models import UserRole
from app.models.therapy import Therapy
from app.schemas.therapy import TherapyCreate
from app.repositories.user_repository import UserRepository
from app.repositories.therapy_repository import TherapyRepository
from app.services.therapy_service import TherapyService
from fastapi import HTTPException


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_non_admin_cannot_create_therapy(db_session):
    user = UserRepository.create(db_session, email="u@example.com", username="u", hashed_password="x", role=UserRole.DOCTOR)
    current_user = {"user_id": user.id, "roles": []}
    tc = TherapyCreate(name="Test", cancer_type_scope="scope", description="desc")
    with pytest.raises(HTTPException) as exc:
        TherapyService.create_therapy(db_session, current_user, tc)
    assert exc.value.status_code == 403


def test_admin_can_crud_therapy(db_session):
    admin = UserRepository.create(db_session, email="a@example.com", username="a", hashed_password="x", role=UserRole.DOCTOR)
    # give admin role field directly as the service only checks roles list
    current_user = {"user_id": admin.id, "roles": ["admin"]}
    # create
    tc = TherapyCreate(name="T1", cancer_type_scope="s", description="d")
    t = TherapyService.create_therapy(db_session, current_user, tc)
    assert t.id is not None

    # list should include
    items = TherapyService.list_therapies(db_session, current_user)
    assert any(x.id == t.id for x in items)

    # get
    got = TherapyService.get_therapy(db_session, current_user, t.id)
    assert got.id == t.id

    # update
    updated = TherapyService.update_therapy(db_session, current_user, t.id, {"description": "new"})
    assert updated.description == "new"

    # delete
    res = TherapyService.delete_therapy(db_session, current_user, t.id)
    assert res is True
    # confirm gone
    with pytest.raises(HTTPException):
        TherapyService.get_therapy(db_session, current_user, t.id)
