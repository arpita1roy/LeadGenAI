def test_pending_approvals_empty(client):
    response = client.get("/api/approvals/pending")

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_approval_status(client):
    response = client.post(
        "/api/approvals/",
        json={
            "lead_id": 999,
            "proposed_status": "Hacked",
            "reason": "Testing invalid status"
        }
    )

    assert response.status_code == 422


def test_approval_for_nonexistent_lead(client):
    response = client.post(
        "/api/approvals/",
        json={
            "lead_id": 999999,
            "proposed_status": "Contacted",
            "reason": "Testing missing lead"
        }
    )

    assert response.status_code == 404