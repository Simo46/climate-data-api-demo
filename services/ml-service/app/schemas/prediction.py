from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class WeatherInput(BaseModel):
    """Schema di input per la predizione della temperatura"""
    temperature: float = Field(..., description="Temperatura attuale in °C", ge=-50, le=60)
    humidity: float = Field(..., description="Umidità relativa in %", ge=0, le=100)
    pressure: float = Field(..., description="Pressione atmosferica in hPa", ge=900, le=1100)
    wind_speed: float = Field(..., description="Velocità del vento in km/h", ge=0, le=200)

    # Serve per documentazione (su swagger autocompila l'esempio quando clicchi su try it out)
    # la sintassi piú nuova é model_config = ConfigDict(...) al posto di definire una classe Config interna
    class Config:
        json_schema_extra = {
            "example": {
                "temperature": 28.5,
                "humidity": 65.0,
                "pressure": 1013.25,
                "wind_speed": 12.5
            }
        }

class TemperaturePrediction(BaseModel):
    """Schema di output per la predizione della temperatura"""
    predicted_temperature: float = Field(..., description="Temperatura prevista in °C")
    confidence: Optional[float] = Field(None, description="Livello di confidenza (0-1)", ge=0, le=1)
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp della predizione")
    model_version: str = Field(default="v1.0", description="Versione del modello utilizzato")

    class Config:
        json_schema_extra = {
            "example": {
                "predicted_temperature": 30.2,
                "confidence": 0.85,
                "timestamp": "2025-11-04T10:30:00",
                "model_version": "v1.0"
            }
        }
