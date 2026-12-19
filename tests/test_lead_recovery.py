import pytest

from app.routes import leads as leads_module


def successful_qualification(conversation):
    return {
        "name": "Rahul Sharma",
        "email": "rahul@example.com",
        "company": "TechSolutions",
        "requirements": "AI customer support solution",
        "budget": "50000",
        "timeline": "Within 1 month",
        "score": 100,
        "category": "Hot"
    }


def failed_qualification(conversation):
    raise RuntimeError("Simulated Groq API failure")


def test_create_lead_success(client, monkeypatch):
    monkeypatch.setattr(
        leads_module,
        "run_qualification",
        successful_qualification
    )

    response = client.post(
        "/api/leads/",
        json={"name": "Rahul Sharma"}
    )

    assert response.status_code == 200
    assert response.json()["qualification_status"] == "Qualified"
    assert response.json()["category"] == "Hot"


def test_create_lead_ai_failure_preserves_lead(client, monkeypatch):
    monkeypatch.setattr(
        leads_module,
        "run_qualification",
        failed_qualification
    )

    response = client.post(
        "/api/leads/",
        json={"name": "Rahul Sharma"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul Sharma"
    assert response.json()["qualification_status"] == "Failed"


def test_requalify_success(client, monkeypatch):
    monkeypatch.setattr(
        leads_module,
        "run_qualification",
        successful_qualification
    )

    create_response = client.post(
        "/api/leads/",
        json={"name": "Rahul Sharma"}
    )

    lead_id = create_response.json()["id"]

    response = client.post(
        f"/api/leads/{lead_id}/requalify"
    )

    assert response.status_code == 200
    assert response.json()["qualification_status"] == "Qualified"
    assert response.json()["score"] == 100


def test_requalify_failure_preserves_previous_data(client, monkeypatch):
    monkeypatch.setattr(
        leads_module,
        "run_qualification",
        successful_qualification
    )

    create_response = client.post(
        "/api/leads/",
        json={"name": "Rahul Sharma"}
    )

    lead_id = create_response.json()["id"]
    previous_score = create_response.json()["score"]
    previous_category = create_response.json()["category"]

    monkeypatch.setattr(
        leads_module,
        "run_qualification",
        failed_qualification
    )

    response = client.post(
        f"/api/leads/{lead_id}/requalify"
    )

    assert response.status_code == 502

    get_response = client.get(
        f"/api/leads/{lead_id}"
    )

    assert get_response.status_code == 200
    assert get_response.json()["qualification_status"] == "Failed"
    assert get_response.json()["score"] == previous_score
    assert get_response.json()["category"] == previous_category

def test_duplicate_lead_email_rejected(client, monkeypatch):
    monkeypatch.setattr(
        leads_module,
        "run_qualification",
        successful_qualification
    )

    first_response = client.post(
        "/api/leads/",
        json={
            "name": "Rahul Sharma",
            "email": "rahul@example.com"
        }
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/api/leads/",
        json={
            "name": "Another Person",
            "email": "rahul@example.com"
        }
    )

    assert second_response.status_code == 409