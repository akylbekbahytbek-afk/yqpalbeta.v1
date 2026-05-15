from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _info_path() -> Path:
    return _repo_root() / "ml" / "yqralai_model_info.json"


@lru_cache(maxsize=1)
def get_model_schema() -> dict:
    path = _info_path()
    if not path.exists():
        raise FileNotFoundError(f"model schema file not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "cancer_types" not in data:
        raise ValueError("Invalid model schema file format")
    return data


def get_cancer_type_features(cancer_type: str) -> list[str]:
    schema = get_model_schema()
    cancer_types = schema.get("cancer_types") or {}
    entry = cancer_types.get(cancer_type)
    if not isinstance(entry, dict):
        raise KeyError(f"Unknown cancer_type: {cancer_type}")
    features = entry.get("input_features") or []
    if not isinstance(features, list):
        raise ValueError(f"Invalid feature list for cancer_type: {cancer_type}")
    return features

