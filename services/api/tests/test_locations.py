import pytest
from pydantic import ValidationError

# ============ MODEL TESTS ============================================================

def test_location_model(db):
    """Test modello Location"""
    from app.models import Location
    
    location = Location(
        name="Torino",
        latitude=45.07,
        longitude=7.68,
        country="Italia"
    )
    db.add(location)
    db.commit()
    
    # Verifica salvato correttamente
    assert location.id is not None
    assert location.name == "Torino"
    
    # Verifica query
    retrieved = db.query(Location).filter(Location.name == "Torino").first()
    assert retrieved is not None
    assert retrieved.latitude == 45.07

# ============ SCHEMA TESTS ============================================================

def test_location_schema_valid():
    """Test Pydantic validation - dati validi"""
    from app.schemas import LocationCreate

    location = LocationCreate(
        name="Torino",
        latitude=45.07,
        longitude=7.68,
        country="Italia"
    )
    assert location.name == "Torino"
    assert location.latitude == 45.07
    assert location.country == "Italia"

def test_location_schema_invalid():
    """Test Pydantic validation - dati invalidi"""
    from app.schemas import LocationCreate

    with pytest.raises(ValidationError):
        LocationCreate(
            name="Torino",
            latitude="not a number",
            longitude=7.68,
            country="Italia"
        )

# ============ API ENDPOINT TESTS ====================================================

def test_api_create_location(client):
    """Test POST /locations/ - creare una nuova location"""
    response = client.post(
        "/locations/",
        json={
            "name": "Genova",
            "latitude": 44.41,
            "longitude": 8.93,
            "country": "Italia"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Genova"
    assert data["latitude"] == 44.41
    assert data["longitude"] == 8.93
    assert data["country"] == "Italia"
    assert "id" in data

def test_api_get_all_locations(client, sample_location):
    """Test GET /locations/ - ottenere tutte le locations"""
    response = client.get("/locations/")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["name"] == sample_location.name

def test_api_get_location_by_id(client, sample_location):
    """Test GET /locations/{id} - ottenere una location specifica"""
    response = client.get(f"/locations/{sample_location.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_location.id
    assert data["name"] == sample_location.name
    assert data["latitude"] == sample_location.latitude
    assert data["longitude"] == sample_location.longitude

def test_api_get_location_not_found(client):
    """Test GET /locations/{id} - location inesistente (404)"""
    response = client.get("/locations/9999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

def test_api_update_location(client, sample_location):
    """Test PUT /locations/{id} - aggiornare una location"""
    response = client.put(
        f"/locations/{sample_location.id}",
        json={
            "name": "Milano Aggiornata",
            "latitude": 45.50
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_location.id
    assert data["name"] == "Milano Aggiornata"
    assert data["latitude"] == 45.50
    # Campi non aggiornati rimangono invariati
    assert data["longitude"] == sample_location.longitude

def test_api_update_location_not_found(client):
    """Test PUT /locations/{id} - aggiornare location inesistente (404)"""
    response = client.put(
        "/locations/9999",
        json={"name": "Test"}
    )

    assert response.status_code == 404

def test_api_delete_location(client, sample_location):
    """Test DELETE /locations/{id} - eliminare una location"""
    response = client.delete(f"/locations/{sample_location.id}")

    assert response.status_code == 204

    # Verifica che sia stata effettivamente eliminata
    get_response = client.get(f"/locations/{sample_location.id}")
    assert get_response.status_code == 404

def test_api_delete_location_not_found(client):
    """Test DELETE /locations/{id} - eliminare location inesistente (404)"""
    response = client.delete("/locations/9999")

    assert response.status_code == 404
