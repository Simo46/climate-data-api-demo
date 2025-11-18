from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from app.database import Base

class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey('locations.id'), nullable=False)
    measurement_type = Column(String) # temperature, co2, humidity, etc.
    value = Column(Float)
    unit = Column(String)
    timestamp = Column(DateTime, nullable=False)

    # Relationship (opzionale ma utile per query)
    location = relationship("Location", back_populates="measurements")
