import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "participants": ["first+club@example.com", "second@example.com"]
            }
        }
        self.activity_patch = patch.dict(activities, self.activities, clear=True)
        self.activity_patch.start()
        self.addCleanup(self.activity_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_only_the_selected_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "first+club@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            ["second@example.com"],
        )

    def test_unknown_activity_and_participant_return_404(self):
        missing_activity = self.client.delete(
            "/activities/Unknown/signup", params={"email": "first+club@example.com"}
        )
        missing_participant = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(missing_activity.status_code, 404)
        self.assertEqual(missing_participant.status_code, 404)
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["first+club@example.com", "second@example.com"],
        )


if __name__ == "__main__":
    unittest.main()
