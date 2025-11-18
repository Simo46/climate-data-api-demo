import pytest
from pydantic import ValidationError
from datetime import datetime 

# ============ MODEL TESTS ============================================================

def test_measurement_model(db, sample_location):
    """Test modello Measurement"""
    from app.models import Measurement

    measurement = Measurement(
        location_id=sample_location.id,
        measurement_type="temperature",
        value=22.5,
        unit="celsius",
        timestamp=datetime.now()
    )
    db.add(measurement)
    db.commit()

    # Verifica salvato correttamente
    assert measurement.id is not None
    assert measurement.measurement_type == "temperature"
    assert measurement.value == 22.5
    assert measurement.unit == "celsius"
    assert measurement.location_id == sample_location.id 

    # Verifica query
    retrieved = db.query(Measurement).filter(
        Measurement.location_id == sample_location.id
    ).first()
    assert retrieved is not None
    assert retrieved.measurement_type == "temperature"
    assert retrieved.value == 22.5
    assert retrieved.unit == "celsius"

# ============ SCHEMA TESTS ============================================================

def test_measurement_schema_valid():
    """Test MeasurementCreate con dati validi"""
    from app.schemas import MeasurementCreate
    from datetime import datetime

    now = datetime.now()
    measurement = MeasurementCreate(
        location_id=1,
        measurement_type="temperature",
        value=22.5,
        unit="celsius",
        timestamp=now
    )
    assert measurement.location_id == 1
    assert measurement.value == 22.5
    assert measurement.timestamp == now

def test_measurement_schema_invalid():
    """Test Pydantic validation - dati invalidi"""
    from app.schemas import MeasurementCreate

    now = datetime.now()
    with pytest.raises(ValidationError):
        measurement = MeasurementCreate(
            location_id=1,
            measurement_type=5,
            value=22.5,
            unit="celsius",
            timestamp=now
        )

# ============ API ENDPOINT TESTS ====================================================

def test_api_create_measurement(client, sample_location):
    """Test POST /measurements/ - creare un nuovo measurement"""

    response = client.post(
        "/measurements/",
        json={
            "location_id": sample_location.id,
            "measurement_type": "humidity",
            "value": 60.0,
            "unit": "percent",
            "timestamp": datetime.now().isoformat()
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["measurement_type"] == "humidity"
    assert data["value"] == 60.0
    assert data["unit"] == "percent"
    assert data["location_id"] == sample_location.id
    assert "id" in data

def test_api_get_all_measurements(client, sample_measurement):
    """Test GET /measurements/ - ottenere tutti i measurements"""
    response = client.get("/measurements/")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["measurement_type"] == sample_measurement.measurement_type

def test_api_get_measurement_by_id(client, sample_measurement):
    """Test GET /measurements/{id} - ottenere un measurement specifico"""
    response = client.get(f"/measurements/{sample_measurement.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_measurement.id
    assert data["measurement_type"] == sample_measurement.measurement_type
    assert data["value"] == sample_measurement.value
    assert data["unit"] == sample_measurement.unit
    assert data["location_id"] == sample_measurement.location_id

def test_api_get_measurement_not_found(client):
    """Test GET /measurements/{id} - measurement inesistente (404)"""
    response = client.get("/measurements/9999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

def test_api_update_measurement(client, sample_measurement):
    """Test PUT /measurements/{id} - aggiornare un measurement"""
    response = client.put(
        f"/measurements/{sample_measurement.id}",
        json={
            "value": 25.0,
            "unit": "celsius"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_measurement.id
    assert data["value"] == 25.0
    assert data["unit"] == "celsius"
    # Campi non aggiornati rimangono invariati
    assert data["measurement_type"] == sample_measurement.measurement_type
    assert data["location_id"] == sample_measurement.location_id

def test_api_update_measurement_not_found(client):
    """Test PUT /measurements/{id} - aggiornare measurement inesistente (404)"""
    response = client.put(
        "/measurements/9999",
        json={"value": 100.0}
    )

    assert response.status_code == 404

def test_api_delete_measurement(client, sample_measurement):
    """Test DELETE /measurements/{id} - eliminare un measurement"""
    response = client.delete(f"/measurements/{sample_measurement.id}")

    assert response.status_code == 204

    # Verifica che sia stato effettivamente eliminato
    get_response = client.get(f"/measurements/{sample_measurement.id}")
    assert get_response.status_code == 404

def test_api_delete_measurement_not_found(client):
    """Test DELETE /measurements/{id} - eliminare measurement inesistente (404)"""
    response = client.delete("/measurements/9999")

    assert response.status_code == 404

def test_measurement_location_relationship(db):
    """Test relazione Measurement <-> Location"""
    from app.models import Location, Measurement

    # Crea location
    location = Location(name="Firenze", latitude=43.77, longitude=11.25, country="Italia")
    db.add(location)
    db.commit()

    # Crea measurement collegato
    measurement = Measurement(
        location_id=location.id,
        measurement_type="humidity",
        value=55.0,
        unit="percent",
        timestamp=datetime.now()
    )
    db.add(measurement)
    db.commit()

    # Verifica relazione
    assert measurement.location is not None
    assert measurement.location.name == "Firenze"
    assert measurement.location.latitude == 43.77
    assert measurement.location.country == "Italia"
