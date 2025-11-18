import pytest
from fastapi import status

def test_health_check(client):
    """Test dell'endpoint /health"""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "ml-service"
    assert "timestamp" in data

def test_root_endpoint(client):
    """Test dell'endpoint root /"""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "message" in data
    assert data["message"] == "Climate ML Service"

def test_predict_temperature_success(client):
    """Test predizione temperatura con dati validi"""
    payload = {
        "temperature": 28.5,
        "humidity": 65.0,
        "pressure": 1013.25,
        "wind_speed": 12.5
    }
    response = client.post("/predict/temperature", json=payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    # Verifica campi risposta
    assert "predicted_temperature" in data
    assert "confidence" in data
    assert "timestamp" in data
    assert "model_version" in data

    # Verifica tipi
    assert isinstance(data["predicted_temperature"], float)
    assert isinstance(data["confidence"], float)

    # Step 2: predizione reale (valore variabile basato su modello)
    # Verifica range realistico per temperatura
    assert 10.0 <= data["predicted_temperature"] <= 50.0
    assert 0.0 <= data["confidence"] <= 1.0
    assert data["model_version"] == "v1.0-linear-regression"

def test_predict_temperature_invalid_data(client):
    """Test predizione con dati invalidi"""
    # Temperatura fuori range
    payload = {
        "temperature": 100.0,  # Troppo alta
        "humidity": 65.0,
        "pressure": 1013.25,
        "wind_speed": 12.5
    }
    response = client.post("/predict/temperature", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_predict_temperature_missing_fields(client):
    """Test predizione con campi mancanti"""
    payload = {
        "temperature": 28.5,
        # Manca humidity, pressure, wind_speed
    }
    response = client.post("/predict/temperature", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
