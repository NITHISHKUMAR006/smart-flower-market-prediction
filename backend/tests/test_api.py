from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_service_status():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "dataset_configured" in response.json()


def test_markets_endpoint_returns_documented_shape():
    response = client.get("/api/markets")

    assert response.status_code in (200, 422)
    if response.status_code == 200:
        body = response.json()
        assert {"markets", "flowers", "data_available", "quality"} <= body.keys()


def test_forecast_rejects_blank_flower():
    response = client.post(
        "/api/forecast",
        json={"flower": "   ", "market": "Salem", "horizon_days": 3},
    )

    assert response.status_code == 422


def test_forecast_rejects_horizon_above_limit():
    response = client.post(
        "/api/forecast",
        json={"flower": "Jasmine", "market": "Salem", "horizon_days": 15},
    )

    assert response.status_code == 422


def test_forecast_rejects_missing_market():
    response = client.post(
        "/api/forecast",
        json={"flower": "Jasmine", "horizon_days": 3},
    )

    assert response.status_code == 422
