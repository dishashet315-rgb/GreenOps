
import sys
import os
import pytest

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Welcome to GreenOps" in response.data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_version_endpoint(client):
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json["application"] == "GreenOps"


def test_energy_prediction(client):
    response = client.post(
        "/predict-energy",
        json={
            "cpu_usage": 50,
            "memory_usage": 60
        }
    )

    assert response.status_code == 200
    assert "predicted_energy" in response.json


def test_invalid_energy_prediction(client):
    response = client.post(
        "/predict-energy",
        json={
            "cpu_usage": 150,
            "memory_usage": 60
        }
    )

    assert response.status_code == 400
    assert "error" in response.json
