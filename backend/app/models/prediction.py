from sqlalchemy import Column, Integer, String, ForeignKey, Float, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class PredictionRequest(BaseModel):
    __tablename__ = "prediction_requests"

    patient_id = Column(Integer, ForeignKey("patient.id", ondelete="CASCADE"), nullable=False, index=True)
    therapy_scheme_id = Column(Integer, ForeignKey("therapy_schemes.id", ondelete="RESTRICT"), nullable=False, index=True)
    requested_by_user_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True)
    status = Column(String(20), nullable=False, default="queued")
    error_message = Column(Text, nullable=True)

    patient = relationship("Patient")
    therapy = relationship("Therapy")
    requested_by_user = relationship("User")
    result = relationship("PredictionResult", back_populates="request", uselist=False, cascade="all, delete-orphan")


class PredictionResult(BaseModel):
    __tablename__ = "prediction_results"

    request_id = Column(Integer, ForeignKey("prediction_requests.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    response_prob = Column(Float, nullable=False)
    response_prob_calibrated = Column(Float, nullable=True)
    toxicity_prob = Column(Float, nullable=False)
    model_version = Column(String(100), nullable=False)
    feature_snapshot_json = Column(Text, nullable=False)

    request = relationship("PredictionRequest", back_populates="result")
