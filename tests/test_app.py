from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_page_loads():
    response = client.get("/")

    assert response.status_code == 200
    assert "Smart Study Planner" in response.text


def test_api_creates_plan():
    deadline = date.today() + timedelta(days=7)
    response = client.post(
        "/api/plan",
        json={
            "subject": "Data Structures",
            "available_minutes": 90,
            "deadline": deadline.isoformat(),
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["subject"] == "Data Structures"
    assert body["days_until_deadline"] == 7
    assert len(body["sessions"]) == 5
    assert "suggested study plan" in body["disclaimer"]


def test_api_rejects_past_deadline():
    deadline = date.today() - timedelta(days=1)
    response = client.post(
        "/api/plan",
        json={
            "subject": "Calculus",
            "available_minutes": 60,
            "deadline": deadline.isoformat(),
        },
    )

    assert response.status_code == 400


def test_api_validates_study_time():
    deadline = date.today() + timedelta(days=3)
    response = client.post(
        "/api/plan",
        json={
            "subject": "Python",
            "available_minutes": 5,
            "deadline": deadline.isoformat(),
        },
    )

    assert response.status_code == 422
