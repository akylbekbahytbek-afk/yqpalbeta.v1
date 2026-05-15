from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import require_director
from app.schemas.user import DoctorCreateSchema, UserResponseSchema
from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository
from app.core.logging import logger

router = APIRouter(prefix="/directors", tags=["directors"])


@router.post("/doctors", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def create_doctor(
    payload: DoctorCreateSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_director),
):
    """
    Create a new doctor account as a director.
    The created doctor will be linked to the current director.
    """
    try:
        director_id = current_user.get("user_id")
        
        # Create doctor with director_id
        doctor = AuthService.register(
            db=db,
            email=payload.email,
            username=payload.username,
            password=payload.password,
            full_name=payload.full_name,
            role="doctor",
            director_id=director_id
        )
        
        logger.info(f"Doctor created by director {director_id}: doctor_id={doctor.id}")
        
        return UserResponseSchema.model_validate(doctor)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating doctor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create doctor account"
        )


@router.get("/doctors", response_model=List[UserResponseSchema])
def list_doctors(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_director),
):
    """
    List all doctors created by the current director.
    """
    try:
        director_id = current_user.get("user_id")
        doctors = UserRepository.list_doctors_by_director(db, director_id)
        
        return [UserResponseSchema.model_validate(doc) for doc in doctors]
    except Exception as e:
        logger.error(f"Error listing doctors: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list doctors"
        )
