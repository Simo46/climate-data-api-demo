from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# Schema per richiesta predizione temperatura
class TemperaturePredictionRequest(BaseModel):
    """Richiesta per predire la temperatura futura"""
    location_id: int = Field(..., description="ID della location per cui fare la predizione")
    temperature: float = Field(..., description="Temperatura attuale in °C", ge=-50, le=60)
    humidity: float = Field(..., description="Umidità relativa in %", ge=0, le=100)
    pressure: float = Field(..., description="Pressione atmosferica in hPa", ge=900, le=1100)
    wind_speed: float = Field(..., description="Velocità del vento in km/h", ge=0, le=200)

    class Config:
        json_schema_extra = {
            "example": {
                "location_id": 1,
                "temperature": 28.5,
                "humidity": 65.0,
                "pressure": 1013.25,
                "wind_speed": 12.5
            }
        }

# Schema per risposta predizione
class TemperaturePredictionResponse(BaseModel):
    """Risposta con predizione temperatura"""
    id: int = Field(..., description="ID della predizione salvata")
    location_id: int = Field(..., description="ID della location")
    input_data: dict = Field(..., description="Dati input usati per la predizione")
    predicted_temperature: float = Field(..., description="Temperatura predetta in °C")
    confidence: float = Field(..., description="Livello di confidenza (0-1)")
    model_version: str = Field(..., description="Versione del modello ML utilizzato")
    created_at: datetime = Field(..., description="Timestamp della predizione")

    model_config = {"from_attributes": True}

# Schema per risposta ML service (interno)
class MLServiceResponse(BaseModel):
    """Risposta dal ML service"""
    predicted_temperature: float
    confidence: float
    timestamp: datetime
    model_version: str
