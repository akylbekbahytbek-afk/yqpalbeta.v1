from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.core.database import get_db
from app.core.security import require_doctor, require_director
from app.services.analytics_service import AnalyticsService
from app.core.logging import logger

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/director/dashboard", response_model=Dict[str, Any])
def get_director_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_director),
):
    """
    Get comprehensive analytics dashboard for the current director.
    
    Returns:
    - doctor_count: Total number of doctors managed
    - patient_count: Total patients across all managed doctors
    - prediction_count: Total predictions from all managed doctors
    - cancer_type_distribution: Patient distribution by cancer type (CRC, Lung, etc.)
    - doctors_summary: Summary for each managed doctor
    - predictions_by_doctor: Predictions grouped by doctor (descending)
    - predictions_over_time: Daily prediction count for last 30 days
    """
    try:
        director_id = current_user.get("user_id")
        analytics = AnalyticsService.get_director_analytics(db, director_id)
        
        logger.info(f"Director analytics requested: director_id={director_id}")
        
        return analytics
    except Exception as e:
        logger.error(f"Error retrieving director analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve director analytics"
        )


@router.get("/doctor/dashboard", response_model=Dict[str, Any])
def get_doctor_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_doctor),
):
    """
    Get comprehensive analytics dashboard for the current doctor.
    
    Returns:
    - patient_count: Number of patients created by doctor
    - prediction_count: Total predictions made by doctor
    - predictions_this_week: Predictions from last 7 days
    - cancer_type_distribution: Patient/model distribution by cancer type
    - predictions_over_time: Daily prediction count for last 30 days
    - recent_predictions: List of 10 most recent predictions with details
    """
    try:
        doctor_id = current_user.get("user_id")
        analytics = AnalyticsService.get_doctor_analytics(db, doctor_id)
        
        logger.info(f"Doctor analytics requested: doctor_id={doctor_id}")
        
        return analytics
    except Exception as e:
        logger.error(f"Error retrieving doctor analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve doctor analytics"
        )
