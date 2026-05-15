from sqlalchemy.orm import Session

from app.repositories.audit_repository import AuditRepository


class AuditService:
    @staticmethod
    def list_audit_logs(
        db: Session,
        limit: int = 50,
        offset: int = 0,
        action: str | None = None,
        user_id: int | None = None,
    ):
        safe_limit = max(1, min(limit, 200))
        safe_offset = max(0, offset)
        return AuditRepository.list_audit_logs(
            db=db,
            limit=safe_limit,
            offset=safe_offset,
            action=action,
            user_id=user_id,
        )
