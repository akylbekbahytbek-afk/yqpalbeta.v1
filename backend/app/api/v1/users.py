from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_role
from app.schemas.user import UserResponseSchema
from app.repositories.user_repository import UserRepository

router = APIRouter(prefix="/users", tags=["users"])
CANONICAL_ADMIN_USERS_ENDPOINT = "/api/v1/admin/users"


@router.get(
    "",
    response_model=List[UserResponseSchema],
    deprecated=True,
    summary="(Deprecated) List users",
    description=f"Deprecated compatibility endpoint. Use GET {CANONICAL_ADMIN_USERS_ENDPOINT}.",
)
def list_users(db: Session = Depends(get_db), current_user: dict = Depends(require_role("admin"))):
    """Deprecated. Use /api/v1/admin/users instead."""
    users = UserRepository.list_all(db)
    return [UserResponseSchema.model_validate(u) for u in users]
