from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd

from app.ai.loader import get_models
from app.repositories.patient_repository import PatientRepository
from app.repositories.therapy_repository import TherapyRepository


@dataclass
class PredictionOutput:
    response_prob: float
    response_prob_calibrated: float | None
    model_version: str
    feature_snapshot: Dict
    missing_feature_count: int


THERAPY_TO_CANCER = {
    "folfox": "CRC",
    "5-fu": "CRC",
    "oxaliplatin": "CRC",
    "carboplatin": "Lung",
    "cisplatin": "Lung",
}


def _build_feature_row_legacy(patient, required_columns: list[str]) -> Dict:
    """
    DEPRECATED DO NOT USE.
    Legacy fallback used only by deprecated /predictions flow if that module is invoked directly.
    New model-driven flow uses app.services.model_patient_service and does not call this.
    """
    row: Dict[str, float] = {}
    age = None
    try:
        if patient and getattr(patient, "dob", None):
            age = max(0, (pd.Timestamp.now().date() - patient.dob).days / 365.25)
    except Exception:
        age = None
    gender_male = 1.0 if str(getattr(patient, "gender", "")).strip().lower() == "male" else 0.0
    for col in required_columns:
        lc = str(col).strip().lower()
        if lc == "age_years" and age is not None:
            row[col] = float(age)
        elif lc == "gender_male":
            row[col] = gender_male
        else:
            row[col] = 0.0
    return row


def _resolve_cancer_type(model_bundle: dict, therapy_name: str) -> str:
    mapped = THERAPY_TO_CANCER.get((therapy_name or "").strip().lower())
    cancer_types = list((model_bundle.get("cancer_types") or {}).keys())
    if mapped and mapped in cancer_types:
        return mapped
    if cancer_types:
        return cancer_types[0]
    raise ValueError("No cancer types found in loaded model bundle")


def predict(db, patient_id: int, therapy_scheme_id: int) -> PredictionOutput:
    patient = PatientRepository.get_patient(db, patient_id)
    if patient is None:
        raise ValueError("patient not found")
    therapy = TherapyRepository.get(db, therapy_scheme_id)
    if therapy is None:
        raise ValueError("therapy scheme not found")

    models = get_models()
    model_bundle = models["model_bundle"]
    info = models["info"]
    cancer_type = _resolve_cancer_type(model_bundle, therapy.name)
    cancer_entry = (model_bundle.get("cancer_types") or {}).get(cancer_type) or {}
    drug_entry = (cancer_entry.get("drugs") or {}).get(therapy.name)
    if drug_entry is None:
        available = list((cancer_entry.get("drugs") or {}).keys())
        raise ValueError(
            f"Model for therapy '{therapy.name}' not found under cancer type '{cancer_type}'. "
            f"Available therapies: {available}"
        )

    required_cols = list(drug_entry.get("features") or [])
    if not required_cols:
        raise ValueError("Loaded model has empty feature list")

    feature_row = _build_feature_row_legacy(patient=patient, required_columns=required_cols)
    missing_count = sum(1 for _, v in feature_row.items() if v in (None, "", 0.0))
    x = pd.DataFrame([feature_row], columns=required_cols).fillna(0.0).to_numpy(dtype=float)

    scaler = drug_entry.get("scaler")
    model = drug_entry.get("model")
    if scaler is None or model is None:
        raise ValueError("Loaded model entry is missing scaler or model")

    x_scaled = scaler.transform(x)
    response_prob = float(model.predict_proba(x_scaled)[0][1])
    calibrated_prob = None

    return PredictionOutput(
        response_prob=response_prob,
        response_prob_calibrated=calibrated_prob,
        model_version=f"yqralai_v{info.get('version', 'unknown')}",
        feature_snapshot={
            "cancer_type": cancer_type,
            "therapy_name": therapy.name,
            "features": feature_row,
        },
        missing_feature_count=missing_count,
    )
