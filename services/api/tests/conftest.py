# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Database di test 
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    """Database pulito per ogni test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db):
    """Client FastAPI con database di test"""
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

# ============ FIXTURES PER DATI DI TEST ============

@pytest.fixture
def sample_location(db):
    """Crea una location di test"""
    from app.models import Location

    location = Location(
        name="Milano",
        latitude=45.4642,
        longitude=9.1900,
        country="Italia"
    )
    db.add(location)
    db.commit()
    db.refresh(location)
    return location

@pytest.fixture
def sample_measurement(db, sample_location):
    """Crea un measurement di test (dipende da sample_location)"""
    from app.models import Measurement
    from datetime import datetime

    measurement = Measurement(
        location_id=sample_location.id,
        measurement_type="temperature",
        value=22.5,
        unit="celsius",
        timestamp=datetime.now()
    )
    db.add(measurement)
    db.commit()
    db.refresh(measurement)
    return measurement

@pytest.fixture
def sample_prediction(db, sample_location):
    """Crea una prediction di test (dipende da sample_location)"""
    from app.models import Prediction
    from datetime import datetime

    prediction = Prediction(
        location_id=sample_location.id,
        input_data={
            "temperature": 28.5,
            "humidity": 65.0,
            "pressure": 1013.25,
            "wind_speed": 12.5
        },
        predicted_temperature=29.72,
        confidence=0.85,
        model_version="v1.0-linear-regression"
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction