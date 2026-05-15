from sqlalchemy.orm import Session
from app.models import AuditLog


class AuditRepository:
    @staticmethod
    def create_audit(
        db: Session,
        user_id: int | None,
        action: str,
        entity_type: str,
        entity_id: int | None,
        ip: str | None = None,
        meta_json: str | None = None,
    ):
        log = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            ip=ip,
            meta_json=meta_json,
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def list_audit_logs(
        db: Session,
        limit: int = 50,
        offset: int = 0,
        action: str | None = None,
        user_id: int | None = None,
    ):
        q = db.query(AuditLog)
        if action:
            q = q.filter(AuditLog.action == action)
        if user_id is not None:
            q = q.filter(AuditLog.user_id == user_id)
        return q.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()
