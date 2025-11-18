from pydantic import BaseModel, Field
from datetime import datetime

# Schema base con campi comuni
class MeasurementBase(BaseModel):
    location_id: int = Field(..., description="ID of the location where the measurement was taken")
    measurement_type: str = Field(..., description="Type of the measurement (e.g., temperature, humidity)")
    value: float = Field(..., description="Value of the measurement")
    unit: str = Field(..., description="Unit of the measurement (e.g., °C, %)")
    timestamp: datetime = Field(..., description="Timestamp of the measurement")

# Schema per creare un measurement (senza id)
class MeasurementCreate(MeasurementBase):
    pass

# Schema per aggiornare un measurement (tutti i campi opzionali)
class MeasurementUpdate(BaseModel):
    location_id: int | None = Field(None, description="ID of the location where the measurement was taken")
    measurement_type: str | None = Field(None, description="Type of the measurement (e.g., temperature, humidity)")
    value: float | None = Field(None, description="Value of the measurement")
    unit: str | None = Field(None, description="Unit of the measurement (e.g., °C, %)")
    timestamp: datetime | None = Field(None, description="Timestamp of the measurement")

# Schema per risposta API (con id)
class MeasurementResponse(MeasurementBase):
    id: int = Field(..., description="Unique identifier for the measurement")

    model_config = {"from_attributes": True}  # Permette conversione da SQLAlchemy model
