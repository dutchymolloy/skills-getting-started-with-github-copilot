from copy import deepcopy

import pytest


def test_root_redirects_to_frontend(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_data(client, activity_data):
    expected = deepcopy(activity_data)

    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == expected


def test_signup_adds_participant_to_activity(client):
    email = "new+chess@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "first+club@example.com",
        "second@example.com",
        email,
    ]


@pytest.mark.parametrize(
    ("activity", "params", "status", "detail"),
    [
        ("Unknown", {"email": "new@example.com"}, 404, "Activity not found"),
        (
            "Chess Club",
            {"email": "first+club@example.com"},
            400,
            "Student already signed up for this activity",
        ),
        ("Chess Club", {}, 422, None),
    ],
)
def test_signup_rejects_invalid_requests(client, activity_data, activity, params, status, detail):
    expected = deepcopy(activity_data)

    response = client.post(f"/activities/{activity}/signup", params=params)

    assert response.status_code == status
    if detail is not None:
        assert response.json()["detail"] == detail
    assert client.get("/activities").json() == expected
