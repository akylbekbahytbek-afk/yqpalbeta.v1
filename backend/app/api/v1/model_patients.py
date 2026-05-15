from __future__ import annotations

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.model_patient import (
    ModelCancerTypesOut,
    ModelPatientCreate,
    ModelPatientOut,
    ModelPatientUpdate,
    ModelPredictionCreate,
    ModelPredictionListItem,
    ModelPredictionOut,
    ModelSchemaOut,
)
from app.services.model_patient_service import ModelPatientService
from app.services.recommendations_service import RecommendationsService

# Canonical inference flow endpoints:
# - /api/v1/model-patients
# - /api/v1/model-predictions
router = APIRouter(tags=["model"])


@router.get("/model-schema", response_model=ModelSchemaOut)
def get_model_schema():
    return ModelPatientService.get_model_schema_summary()


@router.get("/model-schema/cancer-types", response_model=ModelCancerTypesOut)
def get_model_schema_cancer_types():
    schema = ModelPatientService.get_model_schema_summary()
    return ModelCancerTypesOut(cancer_types=sorted(list((schema.get("cancer_types") or {}).keys())))


@router.get("/model-schema/{cancer_type}")
def get_model_schema_for_cancer_type(cancer_type: str):
    schema = ModelPatientService.get_model_schema_summary()
    cancer_cfg = (schema.get("cancer_types") or {}).get(cancer_type)
    if cancer_cfg is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Unknown cancer_type: {cancer_type}")
    return cancer_cfg


@router.post("/model-patients", response_model=ModelPatientOut)
def create_model_patient(
    payload: ModelPatientCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row = ModelPatientService.create_model_patient(
        db,
        current_user,
        cancer_type=payload.cancer_type,
        clinical=payload.clinical,
        immune=payload.immune,
        genes=payload.genes,
        msi=payload.msi,
    )
    return ModelPatientOut.model_validate(row)


@router.get("/model-patients", response_model=list[ModelPatientOut])
def list_model_patients(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    rows = ModelPatientService.list_model_patients(db, current_user)
    return [ModelPatientOut.model_validate(row) for row in rows]


@router.get("/model-patients/{model_patient_id}", response_model=ModelPatientOut)
def get_model_patient(
    model_patient_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row = ModelPatientService.get_model_patient(db, current_user, model_patient_id)
    return ModelPatientOut.model_validate(row)


@router.patch("/model-patients/{model_patient_id}", response_model=ModelPatientOut)
def patch_model_patient(
    model_patient_id: int,
    payload: ModelPatientUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row = ModelPatientService.update_model_patient(
        db,
        current_user,
        model_patient_id,
        clinical=payload.clinical,
        immune=payload.immune,
        genes=payload.genes,
        msi=payload.msi,
    )
    return ModelPatientOut.model_validate(row)


@router.delete("/model-patients/{model_patient_id}")
def delete_model_patient(
    model_patient_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    ModelPatientService.delete_model_patient(db, current_user, model_patient_id)
    return {"deleted": True}


@router.post("/model-predictions", response_model=ModelPredictionOut)
def create_model_prediction(
    payload: ModelPredictionCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row, results = ModelPatientService.create_model_prediction(
        db,
        current_user,
        model_patient_id=payload.model_patient_id,
        drugs=payload.drugs,
    )
    return ModelPredictionOut(
        id=row.id,
        model_patient_id=row.model_patient_id,
        cancer_type=row.cancer_type,
        model_version=row.model_version,
        per_drug=results,
        requested_drugs=list(row.requested_drugs or []),
        created_at=row.created_at,
    )


@router.get("/model-predictions", response_model=list[ModelPredictionListItem])
def list_model_predictions(
    model_patient_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    rows = ModelPatientService.list_model_predictions(db, current_user, model_patient_id)

    return [
        ModelPredictionListItem(
            id=row.id,
            model_patient_id=row.model_patient_id,
            cancer_type=row.cancer_type,
            model_version=row.model_version,
            requested_drugs=list(row.requested_drugs or []),
            per_drug=ModelPatientService.build_prediction_results(row),
            created_at=row.created_at,
        )
        for row in rows
    ]


@router.get("/model-predictions/{prediction_id}", response_model=ModelPredictionOut)
def get_model_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row, results = ModelPatientService.get_model_prediction(db, current_user, prediction_id)
    return ModelPredictionOut(
        id=row.id,
        model_patient_id=row.model_patient_id,
        cancer_type=row.cancer_type,
        model_version=row.model_version,
        per_drug=results,
        requested_drugs=list(row.requested_drugs or []),
        created_at=row.created_at,
    )



@router.get("/model-predictions/{prediction_id}/recommendations")
def get_recommendations(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Retrieve existing recommendations for a prediction, or return 404 if none exist."""
    recommendations = RecommendationsService.get_recommendations(db, prediction_id, current_user)
    if recommendations is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No recommendations available. Generate them first.",
        )
    return recommendations


@router.post("/model-predictions/{prediction_id}/recommendations")
def generate_recommendations(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Generate AI lifestyle recommendations for a prediction."""
    recommendations = RecommendationsService.generate_recommendations(db, prediction_id, current_user)
    return recommendations
