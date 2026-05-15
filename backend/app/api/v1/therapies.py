from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.services.therapy_service import TherapyService
from app.schemas.therapy import TherapyCreate, TherapyResponse, TherapyUpdate

router = APIRouter(prefix="/therapies", tags=["therapies"])


@router.get("/", response_model=List[TherapyResponse])
def list_therapies(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    t = TherapyService.list_therapies(db, current_user)
    return [TherapyResponse.model_validate(x) for x in t]


@router.post("/", response_model=TherapyResponse)
def create_therapy(therapy_data: TherapyCreate, db: Session = Depends(get_db), current_user: dict = Depends(require_role("admin"))):
    t = TherapyService.create_therapy(db, current_user, therapy_data)
    return TherapyResponse.model_validate(t)


@router.get("/{therapy_id}", response_model=TherapyResponse)
def get_therapy(therapy_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    t = TherapyService.get_therapy(db, current_user, therapy_id)
    return TherapyResponse.model_validate(t)


@router.patch("/{therapy_id}", response_model=TherapyResponse)
def update_therapy(therapy_id: int, updates: TherapyUpdate, db: Session = Depends(get_db), current_user: dict = Depends(require_role("admin"))):
    updated = TherapyService.update_therapy(db, current_user, therapy_id, updates.model_dump(exclude_none=True))
    return TherapyResponse.model_validate(updated)


@router.delete("/{therapy_id}")
def delete_therapy(therapy_id: int, db: Session = Depends(get_db), current_user: dict = Depends(require_role("admin"))):
    TherapyService.delete_therapy(db, current_user, therapy_id)
    return {"deleted": True}
