import pytest
from fastapi.testclient import TestClient

from main import app
from database import initialize_database


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for each test
    monkeypatch.chdir(tmp_path)
    initialize_database()

    with TestClient(app) as test_client:
        yield test_client


def sample_vehicle():
    return {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Used sedan",
        "horse_power": 160,
        "model_name": "Accord",
        "model_year": 2003,
        "purchase_price": 12500.50,
        "fuel_type": "Gasoline"
    }


def test_get_empty_database(client):
    response = client.get("/vehicle")

    assert response.status_code == 200
    assert response.json() == []


def test_create_vehicle(client):
    response = client.post("/vehicle", json=sample_vehicle())

    assert response.status_code == 201
    assert response.json()["vin"] == "1HGCM82633A004352"
    assert isinstance(response.json()["id"], int)


def test_get_vehicle_by_vin(client):
    client.post("/vehicle", json=sample_vehicle())

    response = client.get("/vehicle/1hgcm82633a004352")

    assert response.status_code == 200
    assert response.json()["manufacturer_name"] == "Honda"


def test_duplicate_vin(client):
    client.post("/vehicle", json=sample_vehicle())

    duplicate = sample_vehicle()
    duplicate["vin"] = duplicate["vin"].lower()

    response = client.post("/vehicle", json=duplicate)

    assert response.status_code == 409


def test_update_vehicle(client):
    vehicle = sample_vehicle()
    client.post("/vehicle", json=vehicle)

    vehicle["purchase_price"] = 11000.00

    response = client.put(
        "/vehicle/1HGCM82633A004352",
        json=vehicle
    )

    assert response.status_code == 200
    assert response.json()["purchase_price"] == "11000.0"


def test_delete_vehicle(client):
    client.post("/vehicle", json=sample_vehicle())

    response = client.delete("/vehicle/1HGCM82633A004352")

    assert response.status_code == 204
    assert response.content == b""

    response = client.get("/vehicle/1HGCM82633A004352")

    assert response.status_code == 404


def test_nonexistent_vehicle(client):
    response = client.get("/vehicle/DOESNOTEXIST")

    assert response.status_code == 404


def test_missing_required_field(client):
    vehicle = sample_vehicle()
    del vehicle["horse_power"]

    response = client.post("/vehicle", json=vehicle)

    assert response.status_code == 422


def test_invalid_horsepower(client):
    vehicle = sample_vehicle()
    vehicle["horse_power"] = "hello"

    response = client.post("/vehicle", json=vehicle)

    assert response.status_code == 422


def test_malformed_json(client):
    response = client.post(
        "/vehicle",
        content='{"vin":',
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400


@pytest.mark.parametrize("field,bad_value", [
    ("horse_power", "160"),
    ("horse_power", True),
    ("model_year", "2003"),
    ("purchase_price", "12500.50"),
    ("vin", "")
])
def test_strict_validation(client, field, bad_value):
    vehicle = sample_vehicle()
    vehicle[field] = bad_value

    response = client.post("/vehicle", json=vehicle)

    assert response.status_code == 422

