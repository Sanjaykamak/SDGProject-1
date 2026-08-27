def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_endpoint(client):
    payload = {
        "location_name": "Aluva",
        "rainfall_mm": 180,
        "forecast_rainfall_mm": 90,
        "river_level": 8.5,
        "elevation_m": 4.0,
        "drainage_score": 3.5,
        "historical_flood_frequency": 7.0,
        "soil_saturation": 0.88,
        "population_density": 9000,
        "distance_to_river": 80,
        "slope": 1.2,
        "land_use": "residential",
    }
    response = client.post("/api/flood/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["probability"] <= 1
    assert body["risk_level"] in {"LOW", "MODERATE", "HIGH", "EXTREME"}
    assert body["contributing_factors"]
    assert "flood risk" in body["explanation"].lower()
    assert body["recommended_action"]


def test_predict_invalid_rainfall(client):
    response = client.post("/api/flood/predict", json={"rainfall_mm": -10})
    assert response.status_code == 422


def test_predict_negative_river_level(client):
    response = client.post("/api/flood/predict", json={"river_level": -2})
    assert response.status_code == 422


def test_predict_invalid_land_use(client):
    response = client.post("/api/flood/predict", json={"land_use": "volcano"})
    assert response.status_code == 422


def test_predict_extreme_rainfall(client):
    response = client.post(
        "/api/flood/predict",
        json={
            "rainfall_mm": 400,
            "forecast_rainfall_mm": 220,
            "river_level": 11,
            "elevation_m": 1.5,
            "drainage_score": 2,
            "historical_flood_frequency": 8,
            "soil_saturation": 0.97,
            "distance_to_river": 40,
            "slope": 0.4,
            "land_use": "wetland",
        },
    )
    assert response.status_code == 200
    assert response.json()["probability"] >= 0.5
    assert response.json()["risk_level"] in {"HIGH", "EXTREME"}


def test_missing_location(client):
    response = client.post("/api/flood/predict", json={"location_id": 99999})
    assert response.status_code == 404
