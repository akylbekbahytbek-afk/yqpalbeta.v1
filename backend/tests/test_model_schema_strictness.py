from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.services import model_patient_service as mps


def _make_row(**kwargs):
    base = {
        "id": 1,
        "owner_user_id": 10,
        "cancer_type": "CRC",
        "clinical": {"age_years": 60, "gender_male": 1, "stage_ord": 3},
        "features": {"SLC10A1": 1.0},
    }
    base.update(kwargs)
    return SimpleNamespace(**base)


def test_create_patient_unknown_clinical_key_returns_400(monkeypatch):
    def _fake_create(db, owner_user_id, cancer_type, clinical, features):
        return _make_row(owner_user_id=owner_user_id, cancer_type=cancer_type, clinical=clinical, features=features)

    monkeypatch.setattr(mps.ModelPatientRepository, "create", _fake_create)
    with pytest.raises(HTTPException) as exc:
        mps.ModelPatientService.create_model_patient(
            db=None,
            current_user={"user_id": 10, "roles": []},
            cancer_type="CRC",
            clinical={"age_years": 60, "gender_male": 1, "stage_ord": 3, "bad_key": 1},
            immune={},
            genes={},
            msi={},
        )
    assert exc.value.status_code == 400
    assert "Unknown clinical keys" in str(exc.value.detail)


def test_create_patient_unknown_feature_key_returns_400(monkeypatch):
    def _fake_create(db, owner_user_id, cancer_type, clinical, features):
        return _make_row(owner_user_id=owner_user_id, cancer_type=cancer_type, clinical=clinical, features=features)

    monkeypatch.setattr(mps.ModelPatientRepository, "create", _fake_create)
    with pytest.raises(HTTPException) as exc:
        mps.ModelPatientService.create_model_patient(
            db=None,
            current_user={"user_id": 10, "roles": []},
            cancer_type="CRC",
            clinical={"age_years": 60, "gender_male": 1, "stage_ord": 3},
            immune={"UNKNOWN_FEATURE": 0.1},
            genes={},
            msi={},
        )
    assert exc.value.status_code == 400
    assert "Unknown non-clinical keys" in str(exc.value.detail)


def test_update_preserves_existing_features_without_heuristic_split(monkeypatch):
    row = _make_row(
        features={
            "SLC10A1": 1.0,
            "CD8 T cells - quanTIseq_lsei_TIL10": 0.2,
        }
    )

    def _fake_get(db, row_id):
        return row

    def _fake_update(db, current_row, clinical=None, features=None):
        current_row.clinical = clinical
        current_row.features = features
        return current_row

    monkeypatch.setattr(mps.ModelPatientRepository, "get", _fake_get)
    monkeypatch.setattr(mps.ModelPatientRepository, "update", _fake_update)

    updated = mps.ModelPatientService.update_model_patient(
        db=None,
        current_user={"user_id": 10, "roles": []},
        model_patient_id=1,
        clinical={"age_years": 61},
        immune={"CD8 T cells - quanTIseq_lsei_TIL10": 0.3},
        genes={},
        msi={},
    )
    assert updated.features["SLC10A1"] == 1.0
    assert updated.features["CD8 T cells - quanTIseq_lsei_TIL10"] == 0.3


def test_schema_vs_bundle_mismatch_raises(monkeypatch, tmp_path: Path):
    mps._load_model_bundle.cache_clear()

    root = tmp_path
    ml_dir = root / "ml"
    ml_dir.mkdir(parents=True, exist_ok=True)
    (ml_dir / "yqralai_models_v1.pkl").write_bytes(b"stub")

    schema = {
        "version": "1.0",
        "cancer_types": {
            "CRC": {
                "drugs": {"5-FU": {"features_required": ["A", "B"]}},
            }
        },
    }
    bundle = {
        "cancer_types": {
            "CRC": {
                "drugs": {
                    "5-FU": {
                        "features": ["B", "A"],
                        "scaler": SimpleNamespace(n_features_in_=2),
                        "model": object(),
                    }
                }
            }
        }
    }

    monkeypatch.setattr(mps, "_repo_root", lambda: root)
    monkeypatch.setattr(mps, "get_model_schema", lambda: schema)
    monkeypatch.setattr(mps.joblib, "load", lambda path: bundle)

    with pytest.raises(RuntimeError) as exc:
        mps._load_model_bundle()
    assert "Feature order mismatch for CRC/5-FU" in str(exc.value)

