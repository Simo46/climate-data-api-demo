from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, String, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey('locations.id'), nullable=False)

    # Dati input per la predizione (salvati come JSON)
    input_data = Column(JSON, nullable=False)

    # Risultato predizione
    predicted_temperature = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    model_version = Column(String, nullable=False)

    # Timestamp automatico
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationship
    location = relationship("Location", back_populates="predictions")
