import os
import subprocess
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.api.v1 import admin, auth, patients, therapies
from app.core.bootstrap import bootstrap_reference_data
from app.core.database import get_db
from app.core.security import get_password_hash
from app.models import Role, User, UserRole


REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "backend"


@pytest.fixture()
def postgres_db_url() -> str:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL-backed readiness tests")
    if "sqlite" in url.lower():
        pytest.skip("SQLite is not supported for readiness/migration verification in this project")
    return url


def _run_alembic_upgrade(postgres_db_url: str) -> None:
    env = os.environ.copy()
    env["DATABASE_URL"] = postgres_db_url
    env.pop("PYTHONPATH", None)
    proc = subprocess.run(
        [sys.executable, "-m", "alembic", "-c", "alembic.ini", "upgrade", "head"],
        cwd=str(BACKEND_DIR),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(
            "Alembic upgrade failed.\nSTDOUT:\n"
            + proc.stdout
            + "\nSTDERR:\n"
            + proc.stderr
        )


def _build_test_client(postgres_db_url: str) -> TestClient:
    engine = create_engine(postgres_db_url)
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    with testing_session_local() as seed_db:
        bootstrap_reference_data(seed_db)

    app = FastAPI()
    app.include_router(auth.router)
    app.include_router(admin.router)
    app.include_router(patients.router)
    app.include_router(therapies.router)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def _grant_admin(postgres_db_url: str, email: str) -> None:
    engine = create_engine(postgres_db_url)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = session_local()
    try:
        user = db.query(User).filter(User.email == email).first()
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        if user is None or admin_role is None:
            raise AssertionError("Unable to grant admin role in test setup")
        if admin_role not in user.roles:
            user.roles.append(admin_role)
            db.commit()
    finally:
        db.close()


def _create_user(postgres_db_url: str, *, email: str, username: str, password: str, full_name: str, role: UserRole) -> None:
    engine = create_engine(postgres_db_url)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = session_local()
    try:
        existing = db.query(User).filter((User.email == email) | (User.username == username)).first()
        if existing is not None:
            return
        user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=get_password_hash(password),
            role=role,
            director_id=None,
            is_active=True,
        )
        db.add(user)
        db.commit()
    finally:
        db.close()


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_alembic_upgrade_creates_phase123_tables(postgres_db_url: str):
    _run_alembic_upgrade(postgres_db_url)
    engine = create_engine(postgres_db_url)
    required_tables = {
        "user",
        "role",
        "user_roles",
        "patient",
        "clinical_profile",
        "lab_result",
        "molecular_marker",
        "audit_logs",
        "therapy_schemes",
    }
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            )
        ).fetchall()
    table_names = {r[0] for r in rows}
    assert required_tables.issubset(table_names)


def test_phase123_api_smoke(postgres_db_url: str):
    _run_alembic_upgrade(postgres_db_url)
    client = _build_test_client(postgres_db_url)

    # Public registration is disabled
    register_u1 = client.post(
        "/auth/register",
        json={"email": "u1@example.com", "username": "u1", "password": "pass123", "full_name": "User One"},
    )
    assert register_u1.status_code == 403

    # Seed users directly for the rest of smoke checks
    _create_user(
        postgres_db_url,
        email="u1@example.com",
        username="u1",
        password="pass123",
        full_name="User One",
        role=UserRole.DOCTOR,
    )
    _create_user(
        postgres_db_url,
        email="u2@example.com",
        username="u2",
        password="pass123",
        full_name="User Two",
        role=UserRole.DOCTOR,
    )

    login_u1 = client.post("/auth/login", json={"email": "u1@example.com", "password": "pass123"})
    assert login_u1.status_code == 200
    u1_login_token = login_u1.json()["access_token"]
    u1_token = u1_login_token

    me_u1 = client.get("/auth/me", headers=_auth_header(u1_login_token))
    assert me_u1.status_code == 200
    assert me_u1.json()["email"] == "u1@example.com"

    logout_u1 = client.post("/auth/logout", headers=_auth_header(u1_login_token))
    assert logout_u1.status_code == 200

    # RBAC check: non-admin denied admin route
    non_admin_call = client.get("/admin/test", headers=_auth_header(u1_token))
    assert non_admin_call.status_code == 403

    # grant admin and verify access
    _grant_admin(postgres_db_url, "u1@example.com")
    admin_login = client.post("/auth/login", json={"email": "u1@example.com", "password": "pass123"})
    admin_token = admin_login.json()["access_token"]
    admin_call = client.get("/admin/test", headers=_auth_header(admin_token))
    assert admin_call.status_code == 200

    # ownership checks setup
    create_patient = client.post(
        "/patients",
        headers=_auth_header(u1_token),
        json={"first_name": "John", "last_name": "Doe", "gender": "male", "external_id": "P-001"},
    )
    assert create_patient.status_code == 200
    patient_id = create_patient.json()["id"]

    login_u2 = client.post("/auth/login", json={"email": "u2@example.com", "password": "pass123"})
    assert login_u2.status_code == 200
    u2_token = login_u2.json()["access_token"]

    # user2 cannot read/update/delete user1 patient
    u2_get_patient = client.get(f"/patients/{patient_id}", headers=_auth_header(u2_token))
    assert u2_get_patient.status_code == 403

    u2_patch_patient = client.patch(
        f"/patients/{patient_id}",
        headers=_auth_header(u2_token),
        json={"first_name": "Hacker"},
    )
    assert u2_patch_patient.status_code == 403

    u2_delete_patient = client.delete(f"/patients/{patient_id}", headers=_auth_header(u2_token))
    assert u2_delete_patient.status_code == 403

    # therapy module checks
    therapies_list_user = client.get("/therapies", headers=_auth_header(u2_token))
    assert therapies_list_user.status_code == 200

    therapy_create_user = client.post(
        "/therapies",
        headers=_auth_header(u2_token),
        json={"name": "UserTherapy", "cancer_type_scope": "x", "description": "x"},
    )
    assert therapy_create_user.status_code == 403

    therapy_create_admin = client.post(
        "/therapies",
        headers=_auth_header(admin_token),
        json={"name": "AdminTherapy", "cancer_type_scope": "solid", "description": "demo"},
    )
    assert therapy_create_admin.status_code == 200
    therapy_id = therapy_create_admin.json()["id"]

    therapy_toggle_admin = client.patch(
        f"/therapies/{therapy_id}",
        headers=_auth_header(admin_token),
        json={"is_active": False},
    )
    assert therapy_toggle_admin.status_code == 200
    assert therapy_toggle_admin.json()["is_active"] is False

    therapy_delete_user = client.delete(f"/therapies/{therapy_id}", headers=_auth_header(u2_token))
    assert therapy_delete_user.status_code == 403

    therapy_delete_admin = client.delete(f"/therapies/{therapy_id}", headers=_auth_header(admin_token))
    assert therapy_delete_admin.status_code == 200
