import json

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.loader import ModelArtifactsNotFoundError
from app.ai.predict import predict as run_predict
from app.core.logging import logger
from app.models import Patient
from app.repositories.audit_repository import AuditRepository
from app.repositories.patient_repository import PatientRepository
from app.repositories.prediction_repository import PredictionRepository


class PredictionsService:
    @staticmethod
    def _is_admin(current_user: dict) -> bool:
        return "admin" in (current_user.get("roles") or [])

    @staticmethod
    def _is_doctor(current_user: dict) -> bool:
        return current_user.get("user_role") == "doctor"

    @staticmethod
    def _is_director(current_user: dict) -> bool:
        return current_user.get("user_role") == "director"

    @staticmethod
    def _check_ownership_or_admin(current_user: dict, patient: Patient):
        if patient is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
        if PredictionsService._is_admin(current_user):
            return True
        if patient.owner_user_id != current_user.get("user_id"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return True

    @staticmethod
    def create_prediction(
        db: Session,
        patient_id: int,
        therapy_scheme_id: int,
        current_user: dict,
        request_ip: str | None = None,
    ):
        # Directors cannot create predictions
        if PredictionsService._is_director(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Directors cannot run predictions. Only doctors can run predictions."
            )
        
        patient = PatientRepository.get_patient(db, patient_id)
        PredictionsService._check_ownership_or_admin(current_user, patient)

        req = PredictionRepository.create_request(
            db,
            patient_id=patient_id,
            therapy_scheme_id=therapy_scheme_id,
            requested_by_user_id=current_user.get("user_id"),
            status="running",
        )
        try:
            AuditRepository.create_audit(
                db,
                current_user.get("user_id"),
                "prediction_created",
                "prediction_request",
                req.id,
                ip=request_ip,
            )
        except Exception:
            logger.exception("Failed to write audit log for prediction_created")
        logger.info("Prediction start: request_id=%s patient_id=%s therapy_scheme_id=%s", req.id, patient_id, therapy_scheme_id)
        try:
            out = run_predict(db, patient_id, therapy_scheme_id)
            res = PredictionRepository.create_result(
                db,
                request_id=req.id,
                response_prob=out.response_prob,
                response_prob_calibrated=out.response_prob_calibrated,
                toxicity_prob=0.0,
                model_version=out.model_version,
                feature_snapshot_json=json.dumps(out.feature_snapshot),
            )
            req = PredictionRepository.update_request_status(db, req, status="done", error_message=None)
            logger.info(
                "Prediction finish: request_id=%s model_version=%s missing_feature_count=%s",
                req.id,
                out.model_version,
                out.missing_feature_count,
            )
            try:
                AuditRepository.create_audit(
                    db,
                    current_user.get("user_id"),
                    "prediction_done",
                    "prediction_request",
                    req.id,
                    ip=request_ip,
                )
            except Exception:
                logger.exception("Failed to write audit log for prediction_done")
            return req
        except ModelArtifactsNotFoundError as exc:
            PredictionRepository.update_request_status(db, req, status="failed", error_message=str(exc))
            try:
                AuditRepository.create_audit(
                    db,
                    current_user.get("user_id"),
                    "prediction_failed",
                    "prediction_request",
                    req.id,
                    ip=request_ip,
                )
            except Exception:
                logger.exception("Failed to write audit log for prediction_failed")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="model artifacts not found")
        except HTTPException:
            PredictionRepository.update_request_status(db, req, status="failed", error_message="request failed")
            raise
        except Exception as exc:
            logger.exception("Prediction failed request_id=%s", req.id)
            PredictionRepository.update_request_status(db, req, status="failed", error_message=str(exc))
            try:
                AuditRepository.create_audit(
                    db,
                    current_user.get("user_id"),
                    "prediction_failed",
                    "prediction_request",
                    req.id,
                    ip=request_ip,
                )
            except Exception:
                logger.exception("Failed to write audit log for prediction_failed")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="prediction failed")

    @staticmethod
    def list_predictions(db: Session, current_user: dict):
        is_admin = PredictionsService._is_admin(current_user)
        return PredictionRepository.list_requests_for_user(db, current_user.get("user_id"), is_admin=is_admin)

    @staticmethod
    def get_prediction(db: Session, prediction_id: int, current_user: dict):
        req = PredictionRepository.get_request(db, prediction_id)
        if req is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prediction not found")
        if not PredictionsService._is_admin(current_user) and req.requested_by_user_id != current_user.get("user_id"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return req

    @staticmethod
    def build_report_html(db: Session, prediction_id: int, current_user: dict) -> str:
        req = PredictionRepository.get_request_for_report(db, prediction_id)
        if req is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prediction not found")
        if not PredictionsService._is_admin(current_user) and req.requested_by_user_id != current_user.get("user_id"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        if req.status != "done":
            if req.status == "failed":
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Prediction failed: {req.error_message or 'unknown error'}",
                )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Prediction status is '{req.status}'. Report is available only for completed predictions.",
            )
        if req.result is None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Prediction result is missing")

        patient = req.patient
        therapy = req.therapy
        requested_user = req.requested_by_user
        result = req.result

        requester_display = "unknown"
        if requested_user is not None:
            requester_display = requested_user.email or requested_user.username or f"user:{requested_user.id}"

        patient_name = ""
        if patient is not None:
            parts = [patient.first_name or "", patient.last_name or ""]
            patient_name = " ".join([p for p in parts if p]).strip()

        feature_snapshot = {}
        if result.feature_snapshot_json:
            try:
                feature_snapshot = json.loads(result.feature_snapshot_json)
            except json.JSONDecodeError:
                feature_snapshot = {"raw_feature_snapshot_json": result.feature_snapshot_json}

        rows = []
        for k, v in feature_snapshot.items():
            rows.append(f"<tr><td>{_html_escape(str(k))}</td><td>{_html_escape(str(v))}</td></tr>")
        snapshot_table = "\n".join(rows) if rows else "<tr><td colspan='2'>No feature snapshot saved</td></tr>"

        calibrated_block = ""
        if result.response_prob_calibrated is not None:
            calibrated_block = f"""
            <p><strong>Calibrated Response Probability:</strong> {result.response_prob_calibrated:.4f}</p>
            """

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>YqpalAI Prediction Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; color: #1f2937; }}
    h1 {{ margin-bottom: 8px; }}
    h2 {{ margin-top: 28px; margin-bottom: 10px; }}
    .muted {{ color: #4b5563; }}
    .box {{ border: 1px solid #d1d5db; border-radius: 8px; padding: 14px; margin-bottom: 16px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ border: 1px solid #d1d5db; padding: 6px 8px; text-align: left; }}
    th {{ background: #f3f4f6; }}
    .warn {{ background: #fff7ed; border-color: #fed7aa; }}
  </style>
</head>
<body>
  <h1>YqpalAI Prediction Report</h1>
  <p class="muted">Generated at: {_html_escape(str(req.updated_at or req.created_at))}</p>

  <div class="box">
    <h2>Prediction</h2>
    <p><strong>Prediction ID:</strong> {req.id}</p>
    <p><strong>Requested At:</strong> {_html_escape(str(req.created_at))}</p>
    <p><strong>Requested By:</strong> {_html_escape(requester_display)}</p>
    <p><strong>Therapy:</strong> {_html_escape(therapy.name if therapy else "unknown")}</p>
  </div>

  <div class="box">
    <h2>Patient Summary</h2>
    <p><strong>Name:</strong> {_html_escape(patient_name or "N/A")}</p>
    <p><strong>Gender:</strong> {_html_escape((patient.gender if patient else None) or "N/A")}</p>
    <p><strong>External ID:</strong> {_html_escape((patient.external_id if patient else None) or "N/A")}</p>
  </div>

  <div class="box">
    <h2>Probabilities</h2>
    <p><strong>Response Probability:</strong> {result.response_prob:.4f}</p>
    {calibrated_block}
    <p><strong>Model Version:</strong> {_html_escape(result.model_version)}</p>
  </div>

  <div class="box">
    <h2>Feature Snapshot</h2>
    <table>
      <thead>
        <tr><th>Feature</th><th>Value</th></tr>
      </thead>
      <tbody>
        {snapshot_table}
      </tbody>
    </table>
  </div>

  <div class="box warn">
    <h2>Disclaimers</h2>
    <p>Public TCGA-based model; not clinical advice.</p>
  </div>
</body>
</html>"""
        return html


def _html_escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#x27;")
    )
