from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.logging import logger
from app.core.security import require_role
from app.models import UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.user import DoctorCreateSchema, DirectorCreateSchema, UserActiveUpdateSchema, UserResponseSchema
from app.services.auth_service import AuthService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/test")
async def admin_test(current_user: dict = Depends(require_role("admin"))):
    """Simple admin-only test endpoint"""
    return {"message": "admin access granted", "user_id": current_user["user_id"]}


@router.post("/directors", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def create_director(
    payload: DirectorCreateSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin")),
):
    try:
        director = AuthService.register(
            db=db,
            email=payload.email,
            username=payload.username,
            password=payload.password,
            full_name=payload.full_name,
            role=UserRole.DIRECTOR,
            director_id=None,
        )
        logger.info("Director created by admin user_id=%s director_id=%s", current_user.get("user_id"), director.id)
        return UserResponseSchema.model_validate(director)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Error creating director: %s", str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create director account",
        )


@router.post("/doctors", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def create_doctor_by_admin(
    payload: DoctorCreateSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin")),
):
    try:
        doctor = AuthService.register(
            db=db,
            email=payload.email,
            username=payload.username,
            password=payload.password,
            full_name=payload.full_name,
            role=UserRole.DOCTOR,
            director_id=payload.director_id,
        )
        logger.info(
            "Doctor created by admin user_id=%s doctor_id=%s director_id=%s",
            current_user.get("user_id"),
            doctor.id,
            doctor.director_id,
        )
        return UserResponseSchema.model_validate(doctor)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Error creating doctor by admin: %s", str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create doctor account",
        )


@router.get("/users", response_model=List[UserResponseSchema])
def list_users_for_admin(
    role: str | None = Query(default=None, description="Filter by role: doctor, director, admin"),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin")),
):
    users = UserRepository.list_for_admin(db=db, role=role, is_active=is_active)
    return [UserResponseSchema.model_validate(u) for u in users]


@router.patch("/users/{user_id}/active", response_model=UserResponseSchema)
def update_user_active(
    user_id: int,
    payload: UserActiveUpdateSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin")),
):
    user = UserRepository.set_active(db=db, user_id=user_id, is_active=payload.is_active)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    logger.info(
        "User active flag changed by admin user_id=%s target_user_id=%s is_active=%s",
        current_user.get("user_id"),
        user_id,
        payload.is_active,
    )
    return UserResponseSchema.model_validate(user)
