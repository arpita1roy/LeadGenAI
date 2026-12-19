def test_invalid_lead_name_type(client):
    response = client.post(
        "/api/leads/",
        json={
            "name": ["Invalid", "Name"]
        }
    )

    assert response.status_code == 422


def test_get_nonexistent_lead(client):
    response = client.get("/api/leads/999999")

    assert response.status_code == 404


def test_requalify_nonexistent_lead(client):
    response = client.post("/api/leads/999999/requalify")

    assert response.status_code == 404