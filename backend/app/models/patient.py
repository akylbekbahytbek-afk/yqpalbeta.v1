from sqlalchemy import Column, String, Integer, ForeignKey, Date, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel


class Patient(BaseModel):
    """
    Legacy clinical entity used by historical clinical/prediction pipelines.

    Patient represents a clinical record used by legacy prediction pipelines.
    """
    __tablename__ = "patient"

    owner_user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    first_name = Column(String(100), nullable=False, index=True)
    last_name = Column(String(100), nullable=True, index=True)
    dob = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True)
    external_id = Column(String(100), nullable=True, index=True)

    clinical_profile = relationship("ClinicalProfile", uselist=False, back_populates="patient", cascade="all, delete-orphan")
    lab_results = relationship("LabResult", back_populates="patient", cascade="all, delete-orphan")
    molecular_markers = relationship("MolecularMarker", back_populates="patient", cascade="all, delete-orphan")


class ClinicalProfile(BaseModel):
    __tablename__ = "clinical_profile"

    patient_id = Column(Integer, ForeignKey("patient.id", ondelete="CASCADE"), unique=True, nullable=False)
    bmi = Column(String(50), nullable=True)
    symptoms = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)

    patient = relationship("Patient", back_populates="clinical_profile")


class LabResult(BaseModel):
    __tablename__ = "lab_result"

    patient_id = Column(Integer, ForeignKey("patient.id", ondelete="CASCADE"), nullable=False, index=True)
    test_name = Column(String(255), nullable=False)
    result_value = Column(String(255), nullable=True)
    unit = Column(String(50), nullable=True)
    collected_at = Column(DateTime, nullable=True)

    patient = relationship("Patient", back_populates="lab_results")


class MolecularMarker(BaseModel):
    __tablename__ = "molecular_marker"

    patient_id = Column(Integer, ForeignKey("patient.id", ondelete="CASCADE"), nullable=False, index=True)
    marker_name = Column(String(255), nullable=False)
    detected = Column(Boolean, default=False)
    value = Column(String(255), nullable=True)
    method = Column(String(100), nullable=True)

    patient = relationship("Patient", back_populates="molecular_markers")
