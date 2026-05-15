from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models import PredictionRequest, PredictionResult


class PredictionRepository:
    @staticmethod
    def create_request(db: Session, patient_id: int, therapy_scheme_id: int, requested_by_user_id: int | None, status: str = "running"):
        req = PredictionRequest(
            patient_id=patient_id,
            therapy_scheme_id=therapy_scheme_id,
            requested_by_user_id=requested_by_user_id,
            status=status,
        )
        db.add(req)
        db.commit()
        db.refresh(req)
        return req

    @staticmethod
    def update_request_status(db: Session, request_obj: PredictionRequest, status: str, error_message: str | None = None):
        request_obj.status = status
        request_obj.error_message = error_message
        db.add(request_obj)
        db.commit()
        db.refresh(request_obj)
        return request_obj

    @staticmethod
    def create_result(
        db: Session,
        request_id: int,
        response_prob: float,
        response_prob_calibrated: float | None,
        model_version: str,
        feature_snapshot_json: str,
        toxicity_prob: float = 0.0,
    ):
        res = PredictionResult(
            request_id=request_id,
            response_prob=response_prob,
            response_prob_calibrated=response_prob_calibrated,
            toxicity_prob=toxicity_prob,
            model_version=model_version,
            feature_snapshot_json=feature_snapshot_json,
        )
        db.add(res)
        db.commit()
        db.refresh(res)
        return res

    @staticmethod
    def get_request(db: Session, prediction_id: int):
        return (
            db.query(PredictionRequest)
            .options(
                joinedload(PredictionRequest.result),
                joinedload(PredictionRequest.patient),
                joinedload(PredictionRequest.therapy),
                joinedload(PredictionRequest.requested_by_user),
            )
            .filter(PredictionRequest.id == prediction_id)
            .first()
        )

    @staticmethod
    def get_request_for_report(db: Session, prediction_id: int):
        return PredictionRepository.get_request(db, prediction_id)

    @staticmethod
    def list_requests_for_user(db: Session, user_id: int, is_admin: bool = False):
        q = db.query(PredictionRequest).options(
            joinedload(PredictionRequest.result),
            joinedload(PredictionRequest.patient),
            joinedload(PredictionRequest.therapy),
            joinedload(PredictionRequest.requested_by_user),
        )
        if not is_admin:
            q = q.filter(PredictionRequest.requested_by_user_id == user_id)
        return q.order_by(PredictionRequest.created_at.desc()).all()
