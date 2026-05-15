from sqlalchemy import Column, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects import postgresql

from .base import BaseModel


class PredictionRecommendation(BaseModel):
    __tablename__ = "prediction_recommendations"

    prediction_id = Column(
        Integer,
        ForeignKey("model_prediction.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    content_json = Column(postgresql.JSONB, nullable=False)

    prediction = relationship("ModelPrediction")
