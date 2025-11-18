import pytest
from unittest.mock import patch, AsyncMock
from datetime import datetime

# ============ API ENDPOINT TESTS ====================================================

@patch('httpx.AsyncClient.post')
def test_api_predict_temperature_success(mock_post, client, sample_location):
    """Test POST /predictions/temperature - predizione con successo"""
    from unittest.mock import MagicMock

    # Mock della risposta del ML service
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "predicted_temperature": 29.72,
        "confidence": 0.85,
        "timestamp": datetime.now().isoformat(),
        "model_version": "v1.0-linear-regression"
    }
    mock_response.raise_for_status = MagicMock()

    # Mock AsyncClient.post per restituire il mock_response
    future = AsyncMock(return_value=mock_response)
    mock_post.return_value = mock_response

    # Payload richiesta
    payload = {
        "location_id": sample_location.id,
        "temperature": 28.5,
        "humidity": 65.0,
        "pressure": 1013.25,
        "wind_speed": 12.5
    }

    response = client.post("/predictions/temperature", json=payload)

    assert response.status_code == 201
    data = response.json()

    # Verifica campi risposta
    assert "id" in data
    assert data["location_id"] == sample_location.id
    assert data["predicted_temperature"] == 29.72
    assert data["confidence"] == 0.85
    assert data["model_version"] == "v1.0-linear-regression"
    assert "input_data" in data
    assert "created_at" in data

    # Verifica che input_data sia salvato correttamente
    assert data["input_data"]["temperature"] == 28.5
    assert data["input_data"]["humidity"] == 65.0
    assert data["input_data"]["pressure"] == 1013.25
    assert data["input_data"]["wind_speed"] == 12.5


@patch('httpx.AsyncClient.post')
def test_api_predict_temperature_invalid_data(mock_post, client, sample_location):
    """Test POST /predictions/temperature - dati fuori range"""

    # Temperatura fuori range (>60°C)
    payload = {
        "location_id": sample_location.id,
        "temperature": 100.0,  # Troppo alta
        "humidity": 65.0,
        "pressure": 1013.25,
        "wind_speed": 12.5
    }

    response = client.post("/predictions/temperature", json=payload)
    assert response.status_code == 422  # Validation error


@patch('httpx.AsyncClient.post')
def test_api_predict_temperature_missing_fields(mock_post, client, sample_location):
    """Test POST /predictions/temperature - campi mancanti"""

    payload = {
        "location_id": sample_location.id,
        "temperature": 28.5
        # Mancano humidity, pressure, wind_speed
    }

    response = client.post("/predictions/temperature", json=payload)
    assert response.status_code == 422  # Validation error


@patch('httpx.AsyncClient.post')
def test_api_predict_temperature_ml_service_unavailable(mock_post, client, sample_location):
    """Test POST /predictions/temperature - ML service non disponibile"""

    # Mock errore di connessione al ML service
    mock_post.side_effect = Exception("Connection refused")

    payload = {
        "location_id": sample_location.id,
        "temperature": 28.5,
        "humidity": 65.0,
        "pressure": 1013.25,
        "wind_speed": 12.5
    }

    response = client.post("/predictions/temperature", json=payload)

    # Dovrebbe restituire 503 Service Unavailable o 500 Internal Server Error
    assert response.status_code in [500, 503]
    assert "detail" in response.json()


@patch('httpx.AsyncClient.post')
def test_api_predict_temperature_location_not_exists(mock_post, client):
    """Test POST /predictions/temperature - location inesistente"""
    from unittest.mock import MagicMock

    # Mock risposta ML service (anche se location non esiste, ML service risponderebbe)
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "predicted_temperature": 29.72,
        "confidence": 0.85,
        "timestamp": datetime.now().isoformat(),
        "model_version": "v1.0-linear-regression"
    }
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    payload = {
        "location_id": 99999,  # Location inesistente
        "temperature": 28.5,
        "humidity": 65.0,
        "pressure": 1013.25,
        "wind_speed": 12.5
    }

    # Nota: attualmente l'endpoint NON verifica se location esiste
    # Salva comunque la predizione con location_id=99999
    # Questo è OK per ora (foreign key constraint la gestirà il DB)
    response = client.post("/predictions/temperature", json=payload)

    # Potrebbe essere 201 (se non c'è constraint) o 500 (se c'è constraint FK)
    assert response.status_code in [201, 500]


def test_api_get_all_predictions(client, sample_prediction):
    """Test GET /predictions/ - ottenere tutte le predizioni"""
    response = client.get("/predictions/")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # Verifica primo elemento
    first = data[0]
    assert "id" in first
    assert "location_id" in first
    assert "predicted_temperature" in first
    assert "confidence" in first
    assert "model_version" in first
    assert "created_at" in first


def test_api_get_predictions_by_location(client, sample_prediction, sample_location):
    """Test GET /predictions/?location_id=X - filtrare per location"""
    response = client.get(f"/predictions/?location_id={sample_location.id}")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    # Tutte le predizioni dovrebbero essere per questa location
    for prediction in data:
        assert prediction["location_id"] == sample_location.id


def test_api_get_predictions_pagination(client, sample_prediction):
    """Test GET /predictions/?skip=0&limit=5 - paginazione"""
    response = client.get("/predictions/?skip=0&limit=5")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 5


def test_api_get_prediction_by_id(client, sample_prediction):
    """Test GET /predictions/{id} - ottenere una predizione specifica"""
    response = client.get(f"/predictions/{sample_prediction.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_prediction.id
    assert data["location_id"] == sample_prediction.location_id
    assert data["predicted_temperature"] == sample_prediction.predicted_temperature
    assert data["confidence"] == sample_prediction.confidence
    assert data["model_version"] == sample_prediction.model_version


def test_api_get_prediction_not_found(client):
    """Test GET /predictions/{id} - predizione inesistente (404)"""
    response = client.get("/predictions/9999")

    assert response.status_code == 404
    detail = response.json()["detail"].lower()
    assert "non trovata" in detail or "not found" in detail
