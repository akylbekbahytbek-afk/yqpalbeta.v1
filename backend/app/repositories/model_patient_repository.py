from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import ModelPatientProfile, ModelPrediction


class ModelPatientRepository:
    @staticmethod
    def create(
        db: Session,
        owner_user_id: int,
        cancer_type: str,
        clinical: dict,
        features: dict,
    ) -> ModelPatientProfile:
        row = ModelPatientProfile(
            owner_user_id=owner_user_id,
            cancer_type=cancer_type,
            clinical=clinical,
            features=features,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return row

    @staticmethod
    def get(db: Session, row_id: int) -> ModelPatientProfile | None:
        return db.query(ModelPatientProfile).filter(ModelPatientProfile.id == row_id).first()

    @staticmethod
    def list_for_user(db: Session, user_id: int, is_admin: bool) -> list[ModelPatientProfile]:
        q = db.query(ModelPatientProfile)
        if not is_admin:
            q = q.filter(ModelPatientProfile.owner_user_id == user_id)
        return q.order_by(ModelPatientProfile.created_at.desc()).all()

    @staticmethod
    def update(
        db: Session,
        row: ModelPatientProfile,
        clinical: dict | None = None,
        features: dict | None = None,
    ) -> ModelPatientProfile:
        if clinical is not None:
            row.clinical = clinical
        if features is not None:
            row.features = features
        db.add(row)
        db.commit()
        db.refresh(row)
        return row

    @staticmethod
    def delete(db: Session, row: ModelPatientProfile) -> None:
        db.delete(row)
        db.commit()


class ModelPredictionRepository:
    @staticmethod
    def create(
        db: Session,
        owner_user_id: int,
        model_patient_id: int,
        cancer_type: str,
        requested_drugs: list[str],
        results: dict,
        model_version: str,
        error_message: str | None = None,
    ) -> ModelPrediction:
        row = ModelPrediction(
            owner_user_id=owner_user_id,
            model_patient_id=model_patient_id,
            cancer_type=cancer_type,
            requested_drugs=requested_drugs,
            results=results,
            model_version=model_version,
            error_message=error_message,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return row

    @staticmethod
    def list_for_user(
        db: Session,
        user_id: int,
        is_admin: bool,
        model_patient_id: int | None = None,
    ) -> list[ModelPrediction]:
        q = db.query(ModelPrediction)
        if not is_admin:
            q = q.filter(ModelPrediction.owner_user_id == user_id)
        if model_patient_id is not None:
            q = q.filter(ModelPrediction.model_patient_id == model_patient_id)
        return q.order_by(ModelPrediction.created_at.desc()).all()

    @staticmethod
    def get(db: Session, row_id: int) -> ModelPrediction | None:
        return db.query(ModelPrediction).filter(ModelPrediction.id == row_id).first()

