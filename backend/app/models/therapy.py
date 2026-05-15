from sqlalchemy import Column, String, Text, Boolean
from .base import BaseModel


class Therapy(BaseModel):
    __tablename__ = "therapy_schemes"

    name = Column(String(150), nullable=False, unique=True, index=True)
    cancer_type_scope = Column(String(100), nullable=True, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
