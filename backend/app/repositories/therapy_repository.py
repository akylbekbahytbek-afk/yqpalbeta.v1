from sqlalchemy.orm import Session
from app.models import Therapy


class TherapyRepository:
    @staticmethod
    def create(db: Session, name: str, cancer_type_scope: str | None = None, description: str | None = None, is_active: bool = True):
        t = Therapy(name=name, cancer_type_scope=cancer_type_scope, description=description, is_active=is_active)
        db.add(t)
        db.commit()
        db.refresh(t)
        return t

    @staticmethod
    def get(db: Session, therapy_id: int):
        return db.query(Therapy).filter(Therapy.id == therapy_id).first()

    @staticmethod
    def list(db: Session, active_only: bool = False):
        q = db.query(Therapy)
        if active_only:
            q = q.filter(Therapy.is_active == True)
        return q.all()

    @staticmethod
    def update(db: Session, therapy: Therapy, updates: dict):
        for k, v in updates.items():
            if hasattr(therapy, k) and v is not None:
                setattr(therapy, k, v)
        db.add(therapy)
        db.commit()
        db.refresh(therapy)
        return therapy

    @staticmethod
    def delete(db: Session, therapy: Therapy):
        db.delete(therapy)
        db.commit()
        return True
