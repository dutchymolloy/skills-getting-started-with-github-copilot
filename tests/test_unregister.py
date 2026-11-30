from copy import deepcopy

import pytest


def test_unregister_removes_only_the_selected_participant(client):
    email = "first+club@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "second@example.com"
    ]


@pytest.mark.parametrize(
    ("activity", "params", "status", "detail"),
    [
        ("Unknown", {"email": "first+club@example.com"}, 404, "Activity not found"),
        (
            "Chess Club",
            {"email": "missing@example.com"},
            404,
            "Student is not signed up for this activity",
        ),
        ("Chess Club", {}, 422, None),
    ],
)
def test_unregister_rejects_invalid_requests(client, activity_data, activity, params, status, detail):
    expected = deepcopy(activity_data)

    response = client.delete(f"/activities/{activity}/signup", params=params)

    assert response.status_code == status
    if detail is not None:
        assert response.json()["detail"] == detail
    assert client.get("/activities").json() == expected
