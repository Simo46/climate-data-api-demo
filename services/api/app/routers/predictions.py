from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import httpx
import os
from loguru import logger

from app.database import get_db
from app.models.prediction import Prediction
from app.schemas.prediction import (
    TemperaturePredictionRequest,
    TemperaturePredictionResponse,
    MLServiceResponse
)

router = APIRouter(
    prefix="/predictions",
    tags=["predictions"]
)

# URL del ML service (da environment variable)
ML_SERVICE_URL = os.getenv("ML_SERVICE_URL", "http://ml-service:8001")

@router.post("/temperature", response_model=TemperaturePredictionResponse, status_code=status.HTTP_201_CREATED)
async def predict_temperature(
    request: TemperaturePredictionRequest,
    db: Session = Depends(get_db)
):
    """
    Predice la temperatura futura per una location.

    Steps:
    1. Chiama ML service con dati meteo
    2. Salva predizione nel database
    3. Restituisce predizione al client
    """
    try:
        # 1. Prepara payload per ML service
        ml_payload = {
            "temperature": request.temperature,
            "humidity": request.humidity,
            "pressure": request.pressure,
            "wind_speed": request.wind_speed
        }

        logger.info(f"Chiamata ML service per location_id={request.location_id}")

        # 2. Chiama ML service via HTTP
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{ML_SERVICE_URL}/predict/temperature",
                json=ml_payload
            )
            response.raise_for_status()

        # 3. Parsa risposta ML service
        ml_response = MLServiceResponse(**response.json())

        logger.info(
            f"Predizione ricevuta: {ml_response.predicted_temperature:.2f}°C "
            f"(confidence: {ml_response.confidence:.2f})"
        )

        # 4. Salva predizione in database
        db_prediction = Prediction(
            location_id=request.location_id,
            input_data=ml_payload,
            predicted_temperature=ml_response.predicted_temperature,
            confidence=ml_response.confidence,
            model_version=ml_response.model_version
        )
        db.add(db_prediction)
        db.commit()
        db.refresh(db_prediction)

        logger.info(f"Predizione salvata con ID: {db_prediction.id}")

        # 5. Restituisci risposta
        return TemperaturePredictionResponse(
            id=db_prediction.id,
            location_id=db_prediction.location_id,
            input_data=db_prediction.input_data,
            predicted_temperature=db_prediction.predicted_temperature,
            confidence=db_prediction.confidence,
            model_version=db_prediction.model_version,
            created_at=db_prediction.created_at
        )

    except httpx.HTTPStatusError as e:
        logger.error(f"ML service error: {e.response.status_code} - {e.response.text}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"ML service non disponibile: {e.response.text}"
        )
    except httpx.RequestError as e:
        logger.error(f"Errore connessione ML service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Impossibile contattare ML service"
        )
    except Exception as e:
        logger.error(f"Errore durante predizione: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Errore interno: {str(e)}"
        )


@router.get("/", response_model=List[TemperaturePredictionResponse])
def get_predictions(
    location_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Ottieni storico predizioni con filtro opzionale per location"""
    query = db.query(Prediction)

    if location_id:
        query = query.filter(Prediction.location_id == location_id)

    predictions = query.order_by(Prediction.created_at.desc()).offset(skip).limit(limit).all()
    return predictions


@router.get("/{prediction_id}", response_model=TemperaturePredictionResponse)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    """Ottieni una predizione specifica per ID"""
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()

    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Predizione con ID {prediction_id} non trovata"
        )

    return prediction
