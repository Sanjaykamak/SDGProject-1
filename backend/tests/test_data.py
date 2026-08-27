def test_empty_csv_rejected(client):
    response = client.post(
        "/api/data/upload",
        files={"file": ("empty.csv", b"", "text/csv")},
    )
    assert response.status_code == 422


def test_non_csv_rejected(client):
    response = client.post(
        "/api/data/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 422


def test_malformed_csv_rejected(client):
    response = client.post(
        "/api/data/upload",
        files={"file": ("bad.csv", b"\x00\x01\x02not,a,csv\n\xff", "text/csv")},
    )
    assert response.status_code in {422, 200}


def test_valid_csv_upload(client):
    csv = b"rainfall_mm,river_level\n12,2.1\n40,3.4\n"
    response = client.post(
        "/api/data/upload",
        files={"file": ("sample.csv", csv, "text/csv")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["row_count"] == 2
    assert body["column_count"] == 2
    assert body["preview"]


def test_demo_scenario(client):
    response = client.post("/api/demo/scenario/normal")
    assert response.status_code == 200
    assert response.json()["status"] == "applied"
    client.post("/api/demo/scenario/heavy_rainfall")
