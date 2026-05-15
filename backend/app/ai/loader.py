from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import joblib

from app.core.logging import logger


class ModelArtifactsNotFoundError(RuntimeError):
    pass


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifacts_dir() -> Path:
    return _repo_root() / "ml"


@lru_cache(maxsize=1)
def _load_models_cached() -> dict:
    artifact_dir = _artifacts_dir()
    info_path = artifact_dir / "yqralai_model_info.json"
    model_bundle_path = artifact_dir / "yqralai_models_v1.pkl"

    info = json.loads(info_path.read_text(encoding="utf-8"))
    model_bundle = joblib.load(model_bundle_path)

    if not isinstance(model_bundle, dict) or "cancer_types" not in model_bundle:
        raise ModelArtifactsNotFoundError("model artifacts not found: invalid model bundle structure")

    logger.info(
        "Loaded ML artifacts: model_version=%s, artifact_dir=%s, cancer_types=%s",
        info.get("version", "unknown"),
        artifact_dir,
        list((model_bundle.get("cancer_types") or {}).keys()),
    )
    return {
        "info": info,
        "model_bundle": model_bundle,
        "artifact_dir": str(artifact_dir),
    }


def _assert_required_artifacts() -> None:
    artifact_dir = _artifacts_dir()
    required = [
        artifact_dir / "yqralai_model_info.json",
        artifact_dir / "yqralai_models_v1.pkl",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise ModelArtifactsNotFoundError(f"model artifacts not found: missing {missing}")


def get_models() -> dict:
    _assert_required_artifacts()
    return _load_models_cached()
