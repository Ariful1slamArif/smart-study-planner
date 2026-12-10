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
    assert len(body["sessions"]) == 8
    assert body["sessions"][-1]["focus"] == "Final rehearsal"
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
    assert response.headers["content-type"].startswith("application/json")
    assert "future date" in response.json()["detail"]


def test_long_plans_spread_across_every_day_with_phases():
    deadline = date.today() + timedelta(days=30)
    response = client.post(
        "/api/plan",
        json={"subject": "Algorithms", "available_minutes": 60, "deadline": deadline.isoformat()},
    )

    sessions = response.json()["sessions"]
    focuses = [session["focus"] for session in sessions]
    assert len(sessions) == 31
    assert sessions[0]["day"] == date.today().isoformat()
    assert sessions[-1]["day"] == deadline.isoformat()
    assert focuses[0] == "Foundation"
    assert "Practice" in focuses and "Active recall" in focuses
    assert focuses[-1] == "Final rehearsal"


def test_recall_days_are_lighter():
    deadline = date.today() + timedelta(days=10)
    response = client.post(
        "/api/plan",
        json={"subject": "Physics", "available_minutes": 100, "deadline": deadline.isoformat()},
    )

    recall = [s for s in response.json()["sessions"] if s["focus"] == "Active recall"]
    assert recall and all(s["duration_minutes"] == 60 for s in recall)


def test_deadline_too_far_is_rejected_as_json():
    deadline = date.today() + timedelta(days=200)
    response = client.post(
        "/api/plan",
        json={"subject": "History", "available_minutes": 60, "deadline": deadline.isoformat()},
    )

    assert response.status_code == 400
    assert "90 days" in response.json()["detail"]


def test_form_shows_friendly_error_for_past_deadline():
    deadline = date.today() - timedelta(days=1)
    response = client.post(
        "/plan",
        data={"subject": "Biology", "available_minutes": "45", "deadline": deadline.isoformat()},
    )

    assert response.status_code == 400
    assert "future date" in response.text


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
