# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(scope="function")
def client():
    """Client FastAPI per i test"""
    with TestClient(app) as c:
        yield c
