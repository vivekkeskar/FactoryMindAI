import pytest
from fastapi.testclient import TestClient

from app.api.main import app, get_database
from app.services.database import FactoryDatabase


@pytest.fixture
def client(tmp_path):
    database = FactoryDatabase(
        tmp_path / "test_factory.db"
    )

    app.dependency_overrides[get_database] = (
        lambda: database
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def create_analysis(client, scenario="overheating"):
    response = client.post(
        "/analyses",
        json={
            "machine_id": "M-101",
            "scenario": scenario,
        },
    )

    assert response.status_code == 201
    return response.json()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_machine_list(client):
    response = client.get("/machines")

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_normal_analysis(client):
    record = create_analysis(client, "normal")

    assert record["execution_status"] == "completed"


def test_critical_analysis(client):
    record = create_analysis(client)

    assert record["execution_status"] == "pending_approval"


def test_analysis_history(client):
    create_analysis(client)

    response = client.get("/analyses")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_analysis_details(client):
    record = create_analysis(client)

    response = client.get(
        f"/analyses/{record['id']}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == record["id"]


def test_approval(client):
    record = create_analysis(client)

    response = client.post(
        f"/analyses/{record['id']}/approval",
        json={"approved": True},
    )

    assert response.status_code == 200
    assert response.json()["execution_status"] == "completed"


def test_rejection(client):
    record = create_analysis(client)

    response = client.post(
        f"/analyses/{record['id']}/approval",
        json={"approved": False},
    )

    assert response.status_code == 200
    assert response.json()["execution_status"] == "rejected"


def test_duplicate_approval(client):
    record = create_analysis(client)
    url = f"/analyses/{record['id']}/approval"

    client.post(url, json={"approved": True})

    response = client.post(
        url,
        json={"approved": True},
    )

    assert response.status_code == 409


def test_invalid_machine(client):
    response = client.post(
        "/analyses",
        json={
            "machine_id": "INVALID",
            "scenario": "normal",
        },
    )

    assert response.status_code == 422


def test_invalid_scenario(client):
    response = client.post(
        "/analyses",
        json={
            "machine_id": "M-101",
            "scenario": "INVALID",
        },
    )

    assert response.status_code == 422


def test_missing_analysis(client):
    response = client.get("/analyses/unknown")

    assert response.status_code == 404


def test_invalid_approval_value(client):
    record = create_analysis(client)

    response = client.post(
        f"/analyses/{record['id']}/approval",
        json={"approved": "yes"},
    )

    assert response.status_code == 422


def test_digital_twin_export(client):
    response = client.get("/digital-twin/export")

    assert response.status_code == 200
    assert response.text.startswith("#usda")
    assert "factory_twin.usda" in response.headers[
        "content-disposition"
    ]


def test_digital_twin_machine_status(client):
    create_analysis(client, "overheating")

    response = client.get("/digital-twin/export")

    assert response.status_code == 200
    assert "M_101" in response.text
    assert 'factory:status = "critical"' in response.text


def test_digital_twin_sensor_data(client):
    create_analysis(client, "overheating")

    response = client.get("/digital-twin/export")

    assert response.status_code == 200
    assert "sensor:temperature" in response.text
    assert "sensor:vibration" in response.text
    assert "sensor:pressure" in response.text
    assert "sensor:load" in response.text


def test_api_token_missing(client, monkeypatch):
    monkeypatch.setenv("FACTORY_API_TOKEN", "test-token")

    response = client.get("/machines")

    assert response.status_code == 401


def test_api_token_invalid(client, monkeypatch):
    monkeypatch.setenv("FACTORY_API_TOKEN", "test-token")

    response = client.get(
        "/machines",
        headers={"X-Factory-Token": "wrong-token"},
    )

    assert response.status_code == 401


def test_api_token_valid(client, monkeypatch):
    monkeypatch.setenv("FACTORY_API_TOKEN", "test-token")

    response = client.get(
        "/machines",
        headers={"X-Factory-Token": "test-token"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_health_remains_public(client, monkeypatch):
    monkeypatch.setenv("FACTORY_API_TOKEN", "test-token")

    response = client.get("/health")

    assert response.status_code == 200


def test_production_requires_token(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("FACTORY_API_TOKEN", raising=False)

    response = client.get("/machines")

    assert response.status_code == 503


def test_report_requires_token(client, monkeypatch):
    monkeypatch.setenv("FACTORY_API_TOKEN", "test-token")

    response = client.post("/analyses/example/report")

    assert response.status_code == 401
