"""Legacy clinical flow. Use /api/v1/model-patients and /api/v1/model-predictions."""

from typing import List

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.prediction import PredictionCreate, PredictionListItem, PredictionOut
from app.services.predictions_service import PredictionsService

router = APIRouter(prefix="/predictions", tags=["predictions"], deprecated=True)


def _map_prediction(req) -> PredictionOut:
    result = req.result
    return PredictionOut(
        id=req.id,
        patient_id=req.patient_id,
        therapy_scheme_id=req.therapy_scheme_id,
        requested_by_user_id=req.requested_by_user_id,
        status=req.status,
        error_message=req.error_message,
        response_prob=(result.response_prob if result else None),
        response_prob_calibrated=(result.response_prob_calibrated if result else None),
        model_version=(result.model_version if result else None),
        feature_snapshot_json=(result.feature_snapshot_json if result else None),
        created_at=req.created_at,
        updated_at=req.updated_at,
    )


@router.post("", response_model=PredictionOut)
def create_prediction(
    payload: PredictionCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    request_ip = request.client.host if request.client else None
    req = PredictionsService.create_prediction(
        db,
        patient_id=payload.patient_id,
        therapy_scheme_id=payload.therapy_scheme_id,
        current_user=current_user,
        request_ip=request_ip,
    )
    return _map_prediction(req)


@router.get("", response_model=List[PredictionListItem])
def list_predictions(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    rows = PredictionsService.list_predictions(db, current_user)
    out = []
    for req in rows:
        result = req.result
        out.append(
            PredictionListItem(
                id=req.id,
                patient_id=req.patient_id,
                therapy_scheme_id=req.therapy_scheme_id,
                status=req.status,
                created_at=req.created_at,
                response_prob=(result.response_prob if result else None),
                response_prob_calibrated=(result.response_prob_calibrated if result else None),
                model_version=(result.model_version if result else None),
            )
        )
    return out


@router.get("/{prediction_id}", response_model=PredictionOut)
def get_prediction(prediction_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    req = PredictionsService.get_prediction(db, prediction_id, current_user)
    return _map_prediction(req)


@router.get("/{prediction_id}/report", response_class=HTMLResponse)
def get_prediction_report(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    html = PredictionsService.build_report_html(db, prediction_id, current_user)
    return HTMLResponse(content=html, media_type="text/html; charset=utf-8")
