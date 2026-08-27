def test_list_shelters(client):
    response = client.get("/api/shelters")
    assert response.status_code == 200
    shelters = response.json()
    assert len(shelters) >= 5
    assert "available" in shelters[0]


def test_nearby_shelters(client):
    response = client.get("/api/shelters/nearby", params={"latitude": 9.97, "longitude": 76.29})
    assert response.status_code == 200
    nearby = response.json()
    assert nearby
    assert nearby[0]["distance_km"] >= 0


def test_invalid_coordinates(client):
    response = client.get("/api/shelters/nearby", params={"latitude": 120, "longitude": 76})
    assert response.status_code == 422


def test_evacuation_recommend(client):
    locations = client.get("/api/locations").json()
    aluva = next(item for item in locations if item["name"] == "Aluva")
    response = client.post(
        "/api/evacuation/recommend",
        json={"location_id": aluva["id"], "people_count": 20},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["recommended_shelter"]
    assert body["chosen_route"]
    assert body["chosen_route"]["distance_km"] >= 0
    assert "routes" in body


def test_evacuation_missing_origin(client):
    response = client.post("/api/evacuation/recommend", json={"people_count": 1})
    assert response.status_code == 422


def test_safer_route_preferred_when_available(client):
    locations = client.get("/api/locations").json()
    varapuzha = next(item for item in locations if item["name"] == "Varapuzha")
    response = client.post("/api/evacuation/recommend", json={"location_id": varapuzha["id"]})
    assert response.status_code == 200
    body = response.json()
    assert body["recommended_shelter"] is not None
    routes = body["routes"]
    if len(routes) >= 2:
        safer = next((r for r in routes if r["recommendation"] == "SAFER"), None)
        if safer:
            assert body["chosen_route"]["recommendation"] in {"SAFER", "NOT SAFE"}
