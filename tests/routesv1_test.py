from datetime import datetime
from unittest.mock import patch

import pytest


@pytest.fixture
def school_id(client):
    response = client.post(
        "/school",
        json={"name": "EPSI Paris"}
    )

    assert response.status_code == 201

    return response.get_json()["school_id"]


@pytest.fixture
def student_data():
    return {
        "last_name": "Dupont",
        "first_name": "Paul",
        "schedules": [
            {
                "day": day,
                "arrival_time": "08:00",
                "departure_time": "17:00"
            }
            for day in range(7)
        ]
    }


def test_create_school(client):
    response = client.post(
        "/school",
        json={"name": "EPSI Paris"}
    )

    assert response.status_code == 201
    assert response.get_json()["name"] == "EPSI Paris"


def test_create_school_without_name(client):
    response = client.post("/school", json={})

    assert response.status_code == 400


def test_create_student(client, school_id, student_data):
    response = client.post(
        f"/school/{school_id}/student",
        json=student_data
    )

    assert response.status_code == 201
    assert response.get_json()["first_name"] == "Paul"
    assert len(response.get_json()["schedules"]) == 7


def test_invalid_schedules(client, school_id, student_data):
    student_data["schedules"].pop()

    response = client.post(
        f"/school/{school_id}/student",
        json=student_data
    )

    assert response.status_code == 400


def test_school_not_found(client):
    response = client.get("/school/999999/in")

    assert response.status_code == 404


def test_method_not_allowed(client):
    response = client.get("/school")

    assert response.status_code == 405


def test_empty_school(client, school_id):
    response = client.get(f"/school/{school_id}/in")

    assert response.status_code == 200
    assert response.get_json() == {
        "count": 0,
        "students": []
    }


def test_students_in(client, school_id, student_data):
    client.post(
        f"/school/{school_id}/student",
        json=student_data
    )

    with patch("schoolapi.routesv1.datetime") as clock:
        clock.now.return_value = datetime(
            2026, 12, 14, 10, 0
        )

        response = client.get(f"/school/{school_id}/in")

    assert response.status_code == 200
    assert response.get_json()["count"] == 1
    assert response.get_json()["students"][0]["first_name"] == "Paul"


def test_students_out(client, school_id, student_data):
    client.post(
        f"/school/{school_id}/student",
        json=student_data
    )

    with patch("schoolapi.routesv1.datetime") as clock:
        clock.now.return_value = datetime(
            2026, 12, 14, 18, 0
        )

        response = client.get(f"/school/{school_id}/out")

    assert response.status_code == 200
    assert response.get_json()["count"] == 1


@pytest.mark.parametrize(
    "hour, minute, expected_count",
    [
        (7, 59, 0),
        (8, 0, 1),
        (16, 59, 1),
        (17, 0, 0)
    ]
)
def test_attendance_boundaries(
    client, school_id, student_data,
    hour, minute, expected_count
):
    client.post(
        f"/school/{school_id}/student",
        json=student_data
    )

    with patch("schoolapi.routesv1.datetime") as clock:
        clock.now.return_value = datetime(
            2026, 12, 14, hour, minute
        )

        response = client.get(f"/school/{school_id}/in")

    assert response.status_code == 200
    assert response.get_json()["count"] == expected_count