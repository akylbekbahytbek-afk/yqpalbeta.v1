"""
DEV-ONLY diagnostic helper.

This script performs ad hoc local writes and is not part of the canonical
deployment, migration, smoke, or readiness verification path.
"""

import os
import sys

# Ensure backend package is importable when running this script
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import SessionLocal
from app.repositories.user_repository import UserRepository
from app.models import Role, UserRole
from app.services.therapy_service import TherapyService
from app.schemas.therapy import TherapyCreate


def main():
    db = SessionLocal()
    try:
        email = "therapy_admin_test@example.com"
        user = UserRepository.get_by_email(db, email)
        if not user:
            user = UserRepository.create(
                db,
                email=email,
                username="therapy_admin_test",
                hashed_password="fakehash",
                full_name="Therapy Admin Test",
                role=UserRole.DOCTOR,
            )

        admin_role = db.query(Role).filter(Role.name == "admin").first()
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator role")
            db.add(admin_role)
            db.commit()
            db.refresh(admin_role)

        if admin_role not in user.roles:
            user.roles.append(admin_role)
            db.commit()

        current_user = {"user_id": user.id, "roles": [r.name for r in user.roles]}

        tc = TherapyCreate(name="FOLFOX", cancer_type_scope="colorectal", description="FOLFOX regimen")
        therapy = TherapyService.create_therapy(db, current_user, tc)
        print(f"Created therapy id={therapy.id} name={therapy.name}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
