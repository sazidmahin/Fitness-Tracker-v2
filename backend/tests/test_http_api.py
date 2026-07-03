import json
import unittest
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.http_api import FitnessHttpApi


class HttpApiTests(unittest.TestCase):
    def setUp(self):
        tmp_root = Path(__file__).resolve().parents[2] / ".tmp"
        tmp_root.mkdir(exist_ok=True)
        self.db_path = tmp_root / f"fitness-http-{uuid4()}.sqlite3"
        self.api = FitnessHttpApi(str(self.db_path))

    def tearDown(self):
        self.api.close()
        self.db_path.unlink(missing_ok=True)

    def request(self, method, path, body=None, token=None):
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        status, payload, response_headers = self.api.handle(method, path, headers, json.dumps(body).encode() if body is not None else b"")
        self.assertEqual(response_headers["Content-Type"], "application/json")
        return status, json.loads(payload.decode())

    def register(self):
        status, payload = self.request("POST", "/api/v1/auth/register", {"email": "sazid@example.com", "password": "strong-password", "displayName": "Sazid"})
        self.assertEqual(status, 201)
        return payload["data"]["accessToken"]

    def test_auth_seed_workout_and_dashboard_routes(self):
        token = self.register()

        status, profile = self.request("PUT", "/api/v1/profile", {"age": 23, "gender": "MALE", "heightCm": 188}, token)
        self.assertEqual(status, 200)
        self.assertEqual(profile["data"]["heightCm"], 188)

        status, seeded = self.request("POST", "/api/v1/routines/seed/sazid-default", {}, token)
        self.assertEqual(status, 201)
        self.assertEqual(len(seeded["data"]["days"]), 7)

        status, active = self.request("GET", "/api/v1/routines/active", token=token)
        self.assertEqual(status, 200)
        self.assertEqual(active["data"]["name"], "Sazid Fat-Loss + Muscle-Gain Routine v1")

        status, workout = self.request("POST", "/api/v1/workouts/start", {"date": "2026-07-04"}, token)
        self.assertEqual(status, 201)
        self.assertEqual(workout["data"]["focus"], "Full Body Strength + Heavy Legs")
        first_log_id = workout["data"]["exerciseLogs"][0]["id"]

        status, updated_log = self.request("PATCH", f"/api/v1/exercise-logs/{first_log_id}", {"status": "DONE", "actualDurationMin": 10}, token)
        self.assertEqual(status, 200)
        self.assertEqual(updated_log["data"]["status"], "DONE")

        status, dashboard = self.request("GET", "/api/v1/dashboard/today?date=2026-07-04", token=token)
        self.assertEqual(status, 200)
        self.assertEqual(dashboard["data"]["workout"]["id"], workout["data"]["id"])

    def test_progress_photo_upload_validates_and_creates_metadata(self):
        token = self.register()
        status, uploaded = self.request(
            "POST",
            "/api/v1/uploads/progress-photo",
            {
                "logDate": "2026-07-04",
                "photoType": "FRONT",
                "fileName": "front.jpg",
                "contentType": "image/jpeg",
                "contentBase64": "aW1hZ2UtYnl0ZXM=",
                "notes": "Week 1 front photo.",
            },
            token,
        )
        self.assertEqual(status, 201)
        self.assertTrue(uploaded["data"]["fileUrl"].startswith("local://progress-photos/"))

        status, rejected = self.request(
            "POST",
            "/api/v1/uploads/progress-photo",
            {
                "logDate": "2026-07-04",
                "photoType": "FRONT",
                "fileName": "front.txt",
                "contentType": "text/plain",
                "contentBase64": "bm90LWltYWdl",
            },
            token,
        )
        self.assertEqual(status, 400)
        self.assertEqual(rejected["error"]["code"], "INVALID_FILE_TYPE")

    def test_unauthorized_and_not_found_errors_use_contract_envelope(self):
        status, payload = self.request("GET", "/api/v1/profile")
        self.assertEqual(status, 401)
        self.assertFalse(payload["success"])
        self.assertEqual(payload["error"]["code"], "UNAUTHORIZED")

        token = self.register()
        status, payload = self.request("GET", "/api/v1/unknown", token=token)
        self.assertEqual(status, 404)
        self.assertFalse(payload["success"])
        self.assertEqual(payload["error"]["code"], "NOT_FOUND")


if __name__ == "__main__":
    unittest.main()

