from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.model_schema import get_model_schema
from app.models import ModelPatientProfile
from app.repositories.model_patient_repository import ModelPatientRepository, ModelPredictionRepository


def _is_admin(current_user: dict) -> bool:
    return "admin" in (current_user.get("roles") or [])


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


@lru_cache(maxsize=1)
def _load_model_bundle() -> dict:
    model_path = _repo_root() / "ml" / "yqralai_models_v1.pkl"
    if not model_path.exists():
        raise FileNotFoundError(f"model artifacts not found: {model_path}")
    bundle = joblib.load(model_path)
    if not isinstance(bundle, dict) or "cancer_types" not in bundle:
        raise ValueError("Invalid model bundle structure")
    schema = get_model_schema()
    _validate_schema_vs_bundle(schema, bundle)
    return bundle


def _validate_schema_vs_bundle(schema: dict, bundle: dict) -> None:
    schema_cancers = schema.get("cancer_types") or {}
    bundle_cancers = bundle.get("cancer_types") or {}
    for cancer_type, cancer_cfg in schema_cancers.items():
        drugs_cfg = (cancer_cfg or {}).get("drugs") or {}
        bundle_drugs = ((bundle_cancers.get(cancer_type) or {}).get("drugs") or {})
        for drug, schema_drug_cfg in drugs_cfg.items():
            schema_feats = list((schema_drug_cfg or {}).get("features_required") or [])
            bundle_entry = bundle_drugs.get(drug) or {}
            bundle_feats = list(bundle_entry.get("features") or [])
            if schema_feats != bundle_feats:
                raise RuntimeError(
                    f"Feature order mismatch for {cancer_type}/{drug}: schema vs bundle"
                )
            scaler = bundle_entry.get("scaler")
            if scaler is not None and hasattr(scaler, "n_features_in_"):
                scaler_n = int(getattr(scaler, "n_features_in_"))
                if scaler_n != len(schema_feats):
                    raise RuntimeError(
                        f"Scaler feature count mismatch for {cancer_type}/{drug}: "
                        f"scaler={scaler_n}, schema={len(schema_feats)}"
                    )


def _safe_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, bool):
        return float(int(value))
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        raw = value.strip()
        if raw == "":
            return default
        try:
            return float(raw)
        except ValueError:
            return default
    return default


def _safe_binary(value: Any) -> int:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return 1 if float(value) >= 1 else 0
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"1", "true", "yes", "y", "on"}:
            return 1
    return 0


def _validate_cancer_type(cancer_type: str) -> dict:
    schema = get_model_schema()
    cancer_cfg = (schema.get("cancer_types") or {}).get(cancer_type)
    if not isinstance(cancer_cfg, dict):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported cancer_type: {cancer_type}")
    return cancer_cfg


def _validate_clinical(cancer_cfg: dict, clinical: dict[str, Any]) -> dict[str, float]:
    required = list(cancer_cfg.get("clinical_features") or [])
    unknown_clinical = sorted([k for k in clinical.keys() if k not in required])
    if unknown_clinical:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown clinical keys: {unknown_clinical}",
        )
    output: dict[str, float] = {}
    for key in required:
        if key not in clinical:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Missing required clinical field: {key}")
        output[key] = _safe_float(clinical.get(key))
    return output


def _build_non_clinical_features(
    cancer_cfg: dict,
    immune: dict[str, Any],
    genes: dict[str, Any],
    msi: dict[str, Any] | None = None,
    existing: dict[str, Any] | None = None,
) -> dict[str, float]:
    input_features = set(cancer_cfg.get("input_features") or [])
    clinical_features = set(cancer_cfg.get("clinical_features") or [])
    non_clinical_allowed = input_features - clinical_features
    output: dict[str, float] = {}
    existing = existing or {}
    for key, value in existing.items():
        if key not in non_clinical_allowed:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unknown non-clinical keys: {[key]}")
        output[key] = _safe_float(value)
    unknown_immune = sorted([k for k in (immune or {}).keys() if k not in non_clinical_allowed])
    unknown_genes = sorted([k for k in (genes or {}).keys() if k not in non_clinical_allowed])
    unknown_msi = sorted([k for k in (msi or {}).keys() if k not in non_clinical_allowed])
    unknown = sorted(set(unknown_immune + unknown_genes + unknown_msi))
    if unknown:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unknown non-clinical keys: {unknown}")

    for key, value in (immune or {}).items():
        if key in non_clinical_allowed:
            output[key] = _safe_float(value)

    for key, value in (genes or {}).items():
        if key in non_clinical_allowed:
            output[key] = float(_safe_binary(value))
    for key, value in (msi or {}).items():
        if key in non_clinical_allowed:
            output[key] = _safe_float(value)

    # Never store unknown keys.
    return {k: _safe_float(v) for k, v in output.items() if k in non_clinical_allowed}


def _enforce_patient_access(current_user: dict, row: ModelPatientProfile) -> None:
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model patient not found")
    if _is_admin(current_user):
        return
    if row.owner_user_id != current_user.get("user_id"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")


def _ordered_results(raw: dict[str, Any] | None, requested_drugs: list[str] | None = None) -> list[dict[str, Any]]:
    raw = raw or {}
    requested_drugs = list(requested_drugs or [])
    ordered_drugs = requested_drugs + [drug for drug in raw.keys() if drug not in requested_drugs]
    results: list[dict[str, Any]] = []
    for drug in ordered_drugs:
        if drug not in raw:
            continue
        values = raw.get(drug) or {}
        results.append(
            {
                "drug": drug,
                "response_probability": float(values.get("response_probability", 0.0)),
                "missing_required_features": list(values.get("missing_required_features") or []),
            }
        )
    return results


class ModelPatientService:
    # Canonical inference flow service:
    # /api/v1/model-patients and /api/v1/model-predictions.
    @staticmethod
    def get_model_schema_summary() -> dict:
        return get_model_schema()

    @staticmethod
    def build_prediction_results(row) -> list[dict[str, Any]]:
        return _ordered_results(row.results, row.requested_drugs)

    @staticmethod
    def create_model_patient(
        db: Session,
        current_user: dict,
        *,
        cancer_type: str,
        clinical: dict[str, Any],
        immune: dict[str, Any],
        genes: dict[str, Any],
        msi: dict[str, Any],
    ) -> ModelPatientProfile:
        cancer_cfg = _validate_cancer_type(cancer_type)
        validated_clinical = _validate_clinical(cancer_cfg, clinical or {})
        features = _build_non_clinical_features(cancer_cfg, immune or {}, genes or {}, msi=msi or {})
        return ModelPatientRepository.create(
            db,
            owner_user_id=int(current_user["user_id"]),
            cancer_type=cancer_type,
            clinical=validated_clinical,
            features=features,
        )

    @staticmethod
    def list_model_patients(db: Session, current_user: dict) -> list[ModelPatientProfile]:
        return ModelPatientRepository.list_for_user(db, int(current_user["user_id"]), _is_admin(current_user))

    @staticmethod
    def get_model_patient(db: Session, current_user: dict, model_patient_id: int) -> ModelPatientProfile:
        row = ModelPatientRepository.get(db, model_patient_id)
        _enforce_patient_access(current_user, row)
        return row

    @staticmethod
    def update_model_patient(
        db: Session,
        current_user: dict,
        model_patient_id: int,
        *,
        clinical: dict[str, Any] | None,
        immune: dict[str, Any] | None,
        genes: dict[str, Any] | None,
        msi: dict[str, Any] | None,
    ) -> ModelPatientProfile:
        row = ModelPatientRepository.get(db, model_patient_id)
        _enforce_patient_access(current_user, row)
        cancer_cfg = _validate_cancer_type(row.cancer_type)

        merged_clinical_raw = dict(row.clinical or {})
        if clinical:
            merged_clinical_raw.update(clinical)
        merged_clinical = _validate_clinical(cancer_cfg, merged_clinical_raw)

        existing_features = dict(row.features or {})
        merged_features = _build_non_clinical_features(
            cancer_cfg,
            immune=immune or {},
            genes=genes or {},
            msi=msi or {},
            existing=existing_features,
        )

        return ModelPatientRepository.update(db, row, clinical=merged_clinical, features=merged_features)

    @staticmethod
    def delete_model_patient(db: Session, current_user: dict, model_patient_id: int) -> None:
        row = ModelPatientRepository.get(db, model_patient_id)
        _enforce_patient_access(current_user, row)
        ModelPatientRepository.delete(db, row)

    @staticmethod
    def create_model_prediction(
        db: Session,
        current_user: dict,
        *,
        model_patient_id: int,
        drugs: list[str] | None,
    ):
        patient = ModelPatientRepository.get(db, model_patient_id)
        _enforce_patient_access(current_user, patient)

        schema = get_model_schema()
        cancer_cfg = (schema.get("cancer_types") or {}).get(patient.cancer_type) or {}
        available_drugs = list(cancer_cfg.get("available_drugs") or [])
        if not available_drugs:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No available drugs for cancer type")

        requested_drugs = drugs or available_drugs
        unknown = [d for d in requested_drugs if d not in available_drugs]
        if unknown:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported drugs: {unknown}")

        bundle = _load_model_bundle()
        cancer_models = ((bundle.get("cancer_types") or {}).get(patient.cancer_type) or {})
        drug_models = cancer_models.get("drugs") or {}

        patient_features_full: dict[str, float] = {}
        patient_features_full.update({k: _safe_float(v) for k, v in (patient.clinical or {}).items()})
        patient_features_full.update({k: _safe_float(v) for k, v in (patient.features or {}).items()})

        results_list: list[dict[str, Any]] = []
        results_map: dict[str, dict[str, Any]] = {}
        for drug in requested_drugs:
            entry = drug_models.get(drug)
            if not isinstance(entry, dict):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Model for drug '{drug}' is missing")
            model = entry.get("model")
            scaler = entry.get("scaler")
            if model is None or scaler is None:
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Incomplete artifacts for drug '{drug}'")

            feats_required = (
                ((schema.get("cancer_types") or {}).get(patient.cancer_type) or {})
                .get("drugs", {})
                .get(drug, {})
                .get("features_required")
            )
            if not feats_required:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Missing features_required in schema for drug '{drug}'",
                )
            missing_required_features = [feature for feature in feats_required if feature not in patient_features_full]
            x = np.array([[patient_features_full.get(feature, 0.0) for feature in feats_required]], dtype=float)
            x_scaled = scaler.transform(x)
            probability = float(model.predict_proba(x_scaled)[0][1])
            item = {
                "drug": drug,
                "response_probability": probability,
                "missing_required_features": missing_required_features,
            }
            results_list.append(item)
            results_map[drug] = {
                "response_probability": probability,
                "missing_required_features": missing_required_features,
            }

        model_version = f"yqralai_v{schema.get('version', 'unknown')}"
        row = ModelPredictionRepository.create(
            db,
            owner_user_id=int(current_user["user_id"]),
            model_patient_id=patient.id,
            cancer_type=patient.cancer_type,
            requested_drugs=requested_drugs,
            results=results_map,
            model_version=model_version,
        )
        return row, results_list

    @staticmethod
    def list_model_predictions(db: Session, current_user: dict, model_patient_id: int | None):
        if model_patient_id is not None:
            patient = ModelPatientRepository.get(db, model_patient_id)
            _enforce_patient_access(current_user, patient)
        return ModelPredictionRepository.list_for_user(
            db,
            user_id=int(current_user["user_id"]),
            is_admin=_is_admin(current_user),
            model_patient_id=model_patient_id,
        )

    @staticmethod
    def get_model_prediction(db: Session, current_user: dict, prediction_id: int):
        row = ModelPredictionRepository.get(db, prediction_id)
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model prediction not found")
        if not _is_admin(current_user) and row.owner_user_id != current_user.get("user_id"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return row, ModelPatientService.build_prediction_results(row)

    @staticmethod
    def ensure_model_bundle_consistency() -> None:
        _load_model_bundle()
