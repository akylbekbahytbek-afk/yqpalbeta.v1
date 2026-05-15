from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_role
from app.schemas.audit import AuditLogOut
from app.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("", response_model=List[AuditLogOut])
def get_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    action: str | None = Query(default=None),
    user_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin")),
):
    _ = current_user
    rows = AuditService.list_audit_logs(
        db=db,
        limit=limit,
        offset=offset,
        action=action,
        user_id=user_id,
    )
    return [AuditLogOut.model_validate(row) for row in rows]
