from fastapi import APIRouter, HTTPException
from app.schemas.prediction import WeatherInput, TemperaturePrediction
from app.utils.ml_utils import get_predictor
from datetime import datetime
from loguru import logger

router = APIRouter(prefix="/predict", tags=["predictions"])

@router.post("/temperature", response_model=TemperaturePrediction)
async def predict_temperature(weather_data: WeatherInput):
    """
    Predice la temperatura futura basandosi sui dati meteorologici attuali.

    **Versione Step 2**: Usa modello ML reale (LinearRegression).
    """
    try:
        # Ottieni predictor (singleton caricato all'avvio)
        predictor = get_predictor()

        # Esegui predizione
        predicted_temp, confidence = predictor.predict(
            temperature=weather_data.temperature,
            humidity=weather_data.humidity,
            pressure=weather_data.pressure,
            wind_speed=weather_data.wind_speed
        )

        logger.info(
            f"Predizione completata: input={weather_data.dict()}, "
            f"output={predicted_temp:.2f}°C"
        )

        return TemperaturePrediction(
            predicted_temperature=round(predicted_temp, 2),
            confidence=confidence,
            timestamp=datetime.utcnow(),
            model_version="v1.0-linear-regression"
        )

    except FileNotFoundError as e:
        logger.error(f"Modello non trovato: {e}")
        raise HTTPException(
            status_code=503,
            detail="Modello ML non disponibile. Esegui training prima."
        )
    except Exception as e:
        logger.error(f"Errore durante predizione: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Errore durante la predizione: {str(e)}"
        )
