from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from .base import BaseModel


class ModelPatientProfile(BaseModel):
    """
    Canonical inference entity for ML pipeline input.

    ModelPatientProfile represents ML inference input and is NOT a clinical patient record.
    """
    __tablename__ = "model_patient_profile"

    owner_user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    cancer_type = Column(String(50), nullable=False, index=True)
    clinical = Column(JSONB, nullable=False)
    features = Column(JSONB, nullable=False)


class ModelPrediction(BaseModel):
    __tablename__ = "model_prediction"

    owner_user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    model_patient_id = Column(Integer, ForeignKey("model_patient_profile.id", ondelete="CASCADE"), nullable=False, index=True)
    cancer_type = Column(String(50), nullable=False)
    requested_drugs = Column(JSONB, nullable=False)
    results = Column(JSONB, nullable=False)
    model_version = Column(String(100), nullable=False)
    error_message = Column(Text, nullable=True)

    model_patient = relationship("ModelPatientProfile")
