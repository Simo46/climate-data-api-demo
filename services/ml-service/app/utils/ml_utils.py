"""
Utilities per caricamento modello ML e inferenza.
"""
import joblib
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
from loguru import logger

class TemperaturePredictor:
    """Classe per gestire il modello di predizione temperatura"""

    def __init__(self, model_path: str = "app/models/temperature_model.joblib"):
        self.model_path = Path(model_path)
        self.model = None
        self._load_model()

    def _load_model(self):
        """Carica il modello dal disco"""
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"Modello non trovato in: {self.model_path}. "
                    "Esegui 'python app/utils/train_model.py' per generarlo."
                )

            # joblib serve per serializzare oggetti Python su disco
            # significa che joblib può salvare e ricaricare facilmente oggetti complessi (come modelli o dati) in modo efficiente, trasformandoli in file (binario) e ricostruendoli quando servono.
            self.model = joblib.load(self.model_path) # LEGGE coefficienti da file serializzato (salvati precedentemente dal training eseguito una volta sola)
            logger.info(f"✅ Modello caricato da: {self.model_path}")

        except Exception as e:
            logger.error(f"❌ Errore caricamento modello: {e}")
            raise

    def predict(
        self,
        temperature: float,
        humidity: float,
        pressure: float,
        wind_speed: float
    ) -> Tuple[float, float]:
        """
        Esegue predizione temperatura futura.

        Args:
            temperature: Temperatura attuale (°C)
            humidity: Umidità relativa (%)
            pressure: Pressione atmosferica (hPa)
            wind_speed: Velocità vento (km/h)

        Returns:
            Tuple[predicted_temp, confidence]:
                - predicted_temp: Temperatura prevista (°C)
                - confidence: Score di confidenza (0-1)
        """
        if self.model is None:
            raise RuntimeError("Modello non caricato")

        # Prepara input per il modello (stesso ordine del training)
        # Perché doppie parentesi [[...]]? Perché sklearn vuole sempre matrici 2D
        # Visualizzazione:
        #         temp  humidity  pressure  wind
        # riga 0: 28.5     65.0   1013.25  12.5
        X = np.array([[temperature, humidity, pressure, wind_speed]])

        # Predizione: Internamente sklearn applica la formula calcolata durante il training
        # [0] perché predict ritorna sempre un array di predizioni, una per ogni riga
        predicted_temp = self.model.predict(X)[0]

        # Calcola confidence basato su R² del modello
        # In un caso reale useresti cross-validation o prediction intervals
        confidence = 0.85  # Placeholder (R² ≈ 0.93 dal training)

        logger.debug(
            f"Predizione: input={X[0]}, output={predicted_temp:.2f}°C, "
            f"confidence={confidence:.2f}"
        )

        return predicted_temp, confidence

    def get_model_info(self) -> dict:
        """Restituisce informazioni sul modello"""
        if self.model is None:
            return {"status": "not_loaded"}

        return {
            "status": "loaded",
            "model_type": type(self.model).__name__,
            "model_path": str(self.model_path),
            "coefficients": self.model.coef_.tolist() if hasattr(self.model, 'coef_') else None,
            "intercept": float(self.model.intercept_) if hasattr(self.model, 'intercept_') else None
        }


# Singleton globale - caricato all'avvio dell'app
_predictor: Optional[TemperaturePredictor] = None

def get_predictor() -> TemperaturePredictor:
    """
    Restituisce l'istanza singleton del predictor.
    Carica il modello solo una volta all'avvio.
    """
    global _predictor
    if _predictor is None:
        _predictor = TemperaturePredictor()
    return _predictor
