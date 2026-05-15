from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Optional
from urllib import error, request


BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 20
SMOKE_EMAIL = os.getenv("SMOKE_EMAIL", "").strip()
SMOKE_PASSWORD = os.getenv("SMOKE_PASSWORD", "").strip()


@dataclass
class CheckResult:
    name: str
    ok: bool
    details: str


@dataclass
class Response:
    status_code: int
    text: str

    def json(self) -> Any:
        return json.loads(self.text)


def _url(path: str) -> str:
    if path.startswith("http"):
        return path
    if not path.startswith("/"):
        path = "/" + path
    return BASE_URL + path


def _request(method: str, path: str, token: Optional[str] = None, **kwargs):
    headers = dict(kwargs.pop("headers", {}))
    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = None
    if "json" in kwargs:
        headers["Content-Type"] = "application/json"
        data = json.dumps(kwargs.pop("json")).encode("utf-8")

    req = request.Request(_url(path), data=data, headers=headers, method=method.upper())
    try:
        with request.urlopen(req, timeout=TIMEOUT) as resp:
            return Response(status_code=resp.status, text=resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return Response(status_code=exc.code, text=body)


def login_or_fail(email: str, password: str) -> str:
    rl = _request("POST", "/api/v1/auth/login", json={"email": email, "password": password})
    if rl.status_code != 200:
        raise RuntimeError(f"Cannot login {email}. login={rl.status_code} body={rl.text[:300]}")
    return rl.json()["access_token"]


def main() -> int:
    checks: list[CheckResult] = []

    try:
        if not SMOKE_EMAIL or not SMOKE_PASSWORD:
            raise RuntimeError("Set SMOKE_EMAIL and SMOKE_PASSWORD for a provisioned account before running smoke_test.py")
        user_token = login_or_fail(SMOKE_EMAIL, SMOKE_PASSWORD)
        checks.append(CheckResult("Auth login", True, "provisioned user login ok"))
    except Exception as exc:
        checks.append(CheckResult("Auth login", False, str(exc)))
        _print_summary(checks)
        return 1

    schema_res = _request("GET", "/api/v1/model-schema", token=user_token)
    if schema_res.status_code != 200:
        checks.append(CheckResult("GET /model-schema", False, f"status={schema_res.status_code} body={schema_res.text[:200]}"))
        _print_summary(checks)
        return 1
    schema = schema_res.json()
    checks.append(CheckResult("GET /model-schema", True, "ok"))

    if "CRC" not in (schema.get("cancer_types") or {}):
        checks.append(CheckResult("CRC schema exists", False, "CRC missing in model info"))
        _print_summary(checks)
        return 1
    crc_cfg = schema["cancer_types"]["CRC"]
    drugs = list(crc_cfg.get("available_drugs") or [])
    if not drugs:
        checks.append(CheckResult("CRC available drugs", False, "empty"))
        _print_summary(checks)
        return 1

    immune_features = [f for f in (crc_cfg.get("input_features") or []) if "quanTIseq" in f]
    cd8_key = next((f for f in immune_features if "CD8 T cells" in f), None)
    treg_key = next((f for f in immune_features if "Regulatory T cells" in f), None)
    if not cd8_key or not treg_key:
        checks.append(CheckResult("CRC immune features", False, "CD8/Treg keys not found"))
        _print_summary(checks)
        return 1

    patient_payload = {
        "cancer_type": "CRC",
        "clinical": {"age_years": 60, "gender_male": 1, "stage_ord": 3},
        "immune": {cd8_key: 0.22, treg_key: 0.08},
        "genes": {"SLC10A1": 1, "SLC10A5": 1},
    }
    create_patient = _request("POST", "/api/v1/model-patients", token=user_token, json=patient_payload)
    checks.append(CheckResult("POST /model-patients", create_patient.status_code == 200, f"status={create_patient.status_code}"))
    if create_patient.status_code != 200:
        _print_summary(checks)
        return 1
    model_patient_id = create_patient.json().get("id")

    pred_payload = {"model_patient_id": model_patient_id, "drugs": [drugs[0]]}
    create_pred = _request("POST", "/api/v1/model-predictions", token=user_token, json=pred_payload)
    checks.append(CheckResult("POST /model-predictions", create_pred.status_code == 200, f"status={create_pred.status_code}"))
    if create_pred.status_code != 200:
        _print_summary(checks)
        return 1

    pred_json = create_pred.json()
    probs_ok = True
    details = []
    for item in pred_json.get("per_drug", []):
        value = item.get("response_probability")
        if not isinstance(value, (int, float)) or value < 0 or value > 1:
            probs_ok = False
        details.append(f"{item.get('drug')}={value}")
    checks.append(CheckResult("Prediction probabilities in [0,1]", probs_ok, ", ".join(details) or "no results"))

    history_res = _request("GET", "/api/v1/model-predictions", token=user_token)
    history_ok = history_res.status_code == 200 and any(row.get("id") == pred_json.get("id") for row in history_res.json())
    checks.append(CheckResult("GET /model-predictions contains new row", history_ok, f"status={history_res.status_code}"))

    _print_summary(checks)
    return 0 if all(c.ok for c in checks) else 1


def _print_summary(results: list[CheckResult]) -> None:
    print(f"Smoke test base URL: {BASE_URL}")
    print("==== Smoke Test Results ====")
    for item in results:
        status = "PASS" if item.ok else "FAIL"
        print(f"[{status}] {item.name}: {item.details}")
    passed = sum(1 for item in results if item.ok)
    print(f"Summary: {passed}/{len(results)} checks passed")


if __name__ == "__main__":
    raise SystemExit(main())
