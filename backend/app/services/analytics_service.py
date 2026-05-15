"""Analytics service for dashboards"""
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any
from app.models import User, ModelPatientProfile, ModelPrediction, UserRole
from app.core.logging import logger


class AnalyticsService:
    """Service for generating aggregated statistics for dashboards"""

    @staticmethod
    def _doctor_ids_subquery(db: Session, director_id: int):
        """Subquery selecting IDs of doctors managed by a director."""
        return db.query(User.id.label("id")).filter(
            User.director_id == director_id,
            User.role == UserRole.DOCTOR,
        ).subquery()

    # ============================================================================
    # DIRECTOR ANALYTICS
    # ============================================================================

    @staticmethod
    def get_director_analytics(db: Session, director_id: int) -> Dict[str, Any]:
        """
        Get comprehensive analytics for a director.
        Includes stats about their managed doctors, patients, and predictions.
        """
        try:
            return {
                "doctor_count": AnalyticsService._get_director_doctor_count(db, director_id),
                "patient_count": AnalyticsService._get_director_total_patients(db, director_id),
                "prediction_count": AnalyticsService._get_director_total_predictions(db, director_id),
                "cancer_type_distribution": AnalyticsService._get_director_cancer_distribution(db, director_id),
                "doctors_summary": AnalyticsService._get_director_doctors_summary(db, director_id),
                "predictions_by_doctor": AnalyticsService._get_director_predictions_by_doctor(db, director_id),
                "predictions_over_time": AnalyticsService._get_director_predictions_timeline(db, director_id),
            }
        except Exception as e:
            logger.error(f"Error generating director analytics: {str(e)}")
            raise

    @staticmethod
    def _get_director_doctor_count(db: Session, director_id: int) -> int:
        """Get count of doctors managed by this director"""
        count = db.query(func.count(User.id)).filter(
            User.director_id == director_id,
            User.role == UserRole.DOCTOR
        ).scalar()
        return count or 0

    @staticmethod
    def _get_director_total_patients(db: Session, director_id: int) -> int:
        """Get total model-patient count across all doctors managed by this director"""
        doctor_ids = AnalyticsService._doctor_ids_subquery(db, director_id)

        # Count canonical model patients owned by these doctors
        count = db.query(func.count(ModelPatientProfile.id)).filter(
            ModelPatientProfile.owner_user_id.in_(select(doctor_ids.c.id))
        ).scalar()
        return count or 0

    @staticmethod
    def _get_director_total_predictions(db: Session, director_id: int) -> int:
        """Get total model-prediction count from all doctors managed by this director"""
        doctor_ids = AnalyticsService._doctor_ids_subquery(db, director_id)

        # Count canonical model predictions made by these doctors
        count = db.query(func.count(ModelPrediction.id)).filter(
            ModelPrediction.owner_user_id.in_(select(doctor_ids.c.id))
        ).scalar()
        return count or 0

    @staticmethod
    def _get_director_cancer_distribution(db: Session, director_id: int) -> Dict[str, int]:
        """Get distribution of patients by cancer type"""
        doctor_ids = AnalyticsService._doctor_ids_subquery(db, director_id)
        
        # Get cancer type distribution for models created by these doctors
        results = db.query(
            ModelPatientProfile.cancer_type,
            func.count(ModelPatientProfile.id).label('count')
        ).filter(
            ModelPatientProfile.owner_user_id.in_(select(doctor_ids.c.id))
        ).group_by(
            ModelPatientProfile.cancer_type
        ).all()
        
        return {cancer_type: count for cancer_type, count in results} if results else {}

    @staticmethod
    def _get_director_doctors_summary(db: Session, director_id: int) -> List[Dict[str, Any]]:
        """Get summary for each doctor managed by the director"""
        doctors = db.query(User).filter(
            User.director_id == director_id,
            User.role == UserRole.DOCTOR
        ).all()
        
        summary = []
        for doctor in doctors:
            doctor_id = doctor.id

            # Count canonical model patients for this doctor
            patient_count = db.query(func.count(ModelPatientProfile.id)).filter(
                ModelPatientProfile.owner_user_id == doctor_id
            ).scalar() or 0

            # Count canonical model predictions for this doctor
            prediction_count = db.query(func.count(ModelPrediction.id)).filter(
                ModelPrediction.owner_user_id == doctor_id
            ).scalar() or 0
            
            summary.append({
                "doctor_id": doctor_id,
                "doctor_name": doctor.full_name or doctor.username,
                "email": doctor.email,
                "patient_count": patient_count,
                "prediction_count": prediction_count,
                "created_at": doctor.created_at.isoformat() if doctor.created_at else None,
            })
        
        return summary

    @staticmethod
    def _get_director_predictions_by_doctor(db: Session, director_id: int) -> List[Dict[str, Any]]:
        """Get model predictions grouped by doctor"""
        doctors = db.query(User).filter(
            User.director_id == director_id,
            User.role == UserRole.DOCTOR
        ).all()
        
        result = []
        for doctor in doctors:
            count = db.query(func.count(ModelPrediction.id)).filter(
                ModelPrediction.owner_user_id == doctor.id
            ).scalar() or 0
            
            result.append({
                "doctor_id": doctor.id,
                "doctor_name": doctor.full_name or doctor.username,
                "prediction_count": count,
            })
        
        return sorted(result, key=lambda x: x['prediction_count'], reverse=True)

    @staticmethod
    def _get_director_predictions_timeline(db: Session, director_id: int) -> List[Dict[str, Any]]:
        """Get model predictions over time (daily aggregation for last 30 days)"""
        doctor_ids = AnalyticsService._doctor_ids_subquery(db, director_id)
        
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        
        # Query predictions grouped by date
        results = db.query(
            func.date(ModelPrediction.created_at).label('date'),
            func.count(ModelPrediction.id).label('count')
        ).filter(
            ModelPrediction.owner_user_id.in_(select(doctor_ids.c.id)),
            ModelPrediction.created_at >= thirty_days_ago
        ).group_by(
            func.date(ModelPrediction.created_at)
        ).order_by(
            func.date(ModelPrediction.created_at)
        ).all()
        
        return [
            {
                "date": str(date),
                "prediction_count": count
            }
            for date, count in results
        ]

    # ============================================================================
    # DOCTOR ANALYTICS
    # ============================================================================

    @staticmethod
    def get_doctor_analytics(db: Session, doctor_id: int) -> Dict[str, Any]:
        """
        Get comprehensive analytics for a doctor.
        Includes stats about their patients, predictions, and performance.
        """
        try:
            return {
                "patient_count": AnalyticsService._get_doctor_patient_count(db, doctor_id),
                "prediction_count": AnalyticsService._get_doctor_prediction_count(db, doctor_id),
                "predictions_this_week": AnalyticsService._get_doctor_predictions_this_week(db, doctor_id),
                "cancer_type_distribution": AnalyticsService._get_doctor_cancer_distribution(db, doctor_id),
                "predictions_over_time": AnalyticsService._get_doctor_predictions_timeline(db, doctor_id),
                "recent_predictions": AnalyticsService._get_doctor_recent_predictions(db, doctor_id),
            }
        except Exception as e:
            logger.error(f"Error generating doctor analytics: {str(e)}")
            raise

    @staticmethod
    def _get_doctor_patient_count(db: Session, doctor_id: int) -> int:
        """Get count of model patients created by this doctor"""
        count = db.query(func.count(ModelPatientProfile.id)).filter(
            ModelPatientProfile.owner_user_id == doctor_id
        ).scalar()
        return count or 0

    @staticmethod
    def _get_doctor_prediction_count(db: Session, doctor_id: int) -> int:
        """Get total model prediction count for this doctor"""
        count = db.query(func.count(ModelPrediction.id)).filter(
            ModelPrediction.owner_user_id == doctor_id
        ).scalar()
        return count or 0

    @staticmethod
    def _get_doctor_predictions_this_week(db: Session, doctor_id: int) -> int:
        """Get model prediction count from the last 7 days"""
        seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
        
        count = db.query(func.count(ModelPrediction.id)).filter(
            ModelPrediction.owner_user_id == doctor_id,
            ModelPrediction.created_at >= seven_days_ago
        ).scalar()
        return count or 0

    @staticmethod
    def _get_doctor_cancer_distribution(db: Session, doctor_id: int) -> Dict[str, int]:
        """Get distribution of patients/models by cancer type"""
        results = db.query(
            ModelPatientProfile.cancer_type,
            func.count(ModelPatientProfile.id).label('count')
        ).filter(
            ModelPatientProfile.owner_user_id == doctor_id
        ).group_by(
            ModelPatientProfile.cancer_type
        ).all()
        
        return {cancer_type: count for cancer_type, count in results} if results else {}

    @staticmethod
    def _get_doctor_predictions_timeline(db: Session, doctor_id: int) -> List[Dict[str, Any]]:
        """Get model predictions over time (daily aggregation for last 30 days)"""
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        
        results = db.query(
            func.date(ModelPrediction.created_at).label('date'),
            func.count(ModelPrediction.id).label('count')
        ).filter(
            ModelPrediction.owner_user_id == doctor_id,
            ModelPrediction.created_at >= thirty_days_ago
        ).group_by(
            func.date(ModelPrediction.created_at)
        ).order_by(
            func.date(ModelPrediction.created_at)
        ).all()
        
        return [
            {
                "date": str(date),
                "prediction_count": count
            }
            for date, count in results
        ]

    @staticmethod
    def _get_doctor_recent_predictions(db: Session, doctor_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most recent model predictions in a shape compatible with existing frontend cards."""
        predictions = db.query(ModelPrediction).filter(
            ModelPrediction.owner_user_id == doctor_id
        ).order_by(
            ModelPrediction.created_at.desc()
        ).limit(limit).all()
        
        result = []
        for pred in predictions:
            patient = db.query(ModelPatientProfile).filter(ModelPatientProfile.id == pred.model_patient_id).first()
            raw_results = pred.results or {}
            best_prob = None
            if isinstance(raw_results, dict) and raw_results:
                probs = []
                for item in raw_results.values():
                    try:
                        probs.append(float((item or {}).get("response_probability", 0.0)))
                    except Exception:
                        continue
                if probs:
                    best_prob = max(probs)
            requested_drugs = list(pred.requested_drugs or [])
            
            result.append({
                "prediction_id": pred.id,
                "patient_name": f"{patient.cancer_type} #{patient.id}" if patient else f"Model Patient #{pred.model_patient_id}",
                "therapy": ", ".join(requested_drugs) if requested_drugs else "N/A",
                "status": "failed" if pred.error_message else "done",
                "created_at": pred.created_at.isoformat() if pred.created_at else None,
                "response_prob": best_prob,
            })
        
        return result
