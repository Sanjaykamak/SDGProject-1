def test_dashboard(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    stats = response.json()["stats"]
    assert stats["monitored_areas"] >= 1
    assert "high_risk" in stats


def test_zones(client):
    response = client.get("/api/flood/zones")
    assert response.status_code == 200
    zones = response.json()
    assert len(zones) >= 5
    sample = zones[0]
    for key in ["latitude", "longitude", "name", "elevation_m", "flood_probability", "risk_level"]:
        assert key in sample


def test_history(client):
    response = client.get("/api/flood/history")
    assert response.status_code == 200
    body = response.json()
    assert body["events"]
    assert body["rainfall_trend"]


def test_alerts(client):
    response = client.get("/api/alerts")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_database_locations(client):
    response = client.get("/api/locations")
    assert response.status_code == 200
    names = {item["name"] for item in response.json()}
    assert "Aluva" in names
    assert "Varapuzha" in names
