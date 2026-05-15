from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.therapy_repository import TherapyRepository
from app.core.logging import logger


class TherapyService:
    @staticmethod
    def _is_admin(current_user: dict) -> bool:
        return "admin" in (current_user.get("roles") or [])

    @staticmethod
    def create_therapy(db: Session, current_user: dict, therapy_data) -> object:
        if not TherapyService._is_admin(current_user):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
        t = TherapyRepository.create(
            db,
            name=therapy_data.name,
            cancer_type_scope=getattr(therapy_data, "cancer_type_scope", None),
            description=getattr(therapy_data, "description", None),
            is_active=getattr(therapy_data, "is_active", True),
        )
        logger.info(f"Therapy created by admin {current_user.get('user_id')}: therapy_id={t.id}")
        return t

    @staticmethod
    def list_therapies(db: Session, current_user: dict, active_only: bool = False):
        return TherapyRepository.list(db, active_only=active_only)

    @staticmethod
    def get_therapy(db: Session, current_user: dict, therapy_id: int):
        t = TherapyRepository.get(db, therapy_id)
        if t is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Therapy not found")
        return t

    @staticmethod
    def update_therapy(db: Session, current_user: dict, therapy_id: int, updates: dict):
        if not TherapyService._is_admin(current_user):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
        t = TherapyRepository.get(db, therapy_id)
        if not t:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Therapy not found")
        updated = TherapyRepository.update(db, t, updates)
        logger.info(f"Therapy updated by admin {current_user.get('user_id')}: therapy_id={therapy_id}")
        return updated

    @staticmethod
    def delete_therapy(db: Session, current_user: dict, therapy_id: int):
        if not TherapyService._is_admin(current_user):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
        t = TherapyRepository.get(db, therapy_id)
        if not t:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Therapy not found")
        TherapyRepository.delete(db, t)
        logger.info(f"Therapy deleted by admin {current_user.get('user_id')}: therapy_id={therapy_id}")
        return True
