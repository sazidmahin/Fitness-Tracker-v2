import base64
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from app.services import FitnessBackend, err


class FitnessHttpApi:
    def __init__(self, db_path: str):
        self.backend = FitnessBackend(db_path)

    def close(self) -> None:
        self.backend.close()

    def handle(self, method: str, raw_path: str, headers: dict[str, str], body: bytes = b"") -> tuple[int, bytes, dict[str, str]]:
        parsed = urlparse(raw_path)
        path = parsed.path.removeprefix("/api/v1") or "/"
        query = {key: values[-1] for key, values in parse_qs(parsed.query).items()}
        payload = self._json_body(body)
        token = self._bearer(headers)

        try:
            status, response = self._dispatch(method.upper(), path, query, payload, token)
        except Exception as exc:
            status, response = 500, err("INTERNAL_ERROR", str(exc))
        return status, json.dumps(response, default=str).encode(), {"Content-Type": "application/json"}

    def _dispatch(self, method: str, path: str, query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        parts = [part for part in path.split("/") if part]
        if path == "/health" and method == "GET":
            return 200, {"success": True, "data": {"status": "ok", "dbConfigured": True}}

        if parts[:1] == ["auth"]:
            return self._auth(method, parts[1:], payload, token)
        if not token:
            return 401, err("UNAUTHORIZED", "Missing bearer token")

        if path == "/profile" and method == "GET":
            return self._status(self.backend.get_profile(token))
        if path == "/profile" and method == "PUT":
            return self._status(self.backend.upsert_profile(token, payload))
        if parts[:1] == ["goals"]:
            return self._goals(method, parts[1:], query, payload, token)
        if parts[:1] == ["routines"]:
            return self._routines(method, parts[1:], query, payload, token)
        if parts[:1] == ["routine-days"]:
            return self._routine_days(method, parts[1:], payload, token)
        if parts[:1] == ["routine-exercises"]:
            return self._routine_exercises(method, parts[1:], payload, token)
        if parts[:1] == ["workouts"]:
            return self._workouts(method, parts[1:], query, payload, token)
        if parts[:1] == ["exercise-logs"]:
            return self._exercise_logs(method, parts[1:], payload, token)
        if parts[:1] == ["exercises"] and parts[1:] == ["history"] and method == "GET":
            return self._status(self.backend.exercise_history(token, query))
        if parts[:1] == ["food-items"]:
            return self._food_items(method, query, payload, token)
        if parts[:1] == ["meal-templates"]:
            return self._meal_templates(method, parts[1:], query, payload, token)
        if parts[:1] == ["meal-logs"]:
            return self._meal_logs(method, parts[1:], query, payload, token)
        if parts[:1] == ["cardio-logs"]:
            return self._cardio_logs(method, parts[1:], query, payload, token)
        if parts[:1] == ["body-metrics"]:
            return self._body_metrics(method, parts[1:], query, payload, token)
        if parts[:1] == ["progress-photos"]:
            return self._progress_photos(method, parts[1:], query, payload, token)
        if parts[:1] == ["checkins"]:
            return self._checkins(method, parts[1:], query, payload, token)
        if parts[:1] == ["uploads"]:
            return self._uploads(method, parts[1:], payload, token)
        if parts[:1] == ["dashboard"] and parts[1:] == ["today"] and method == "GET":
            return self._status(self.backend.dashboard_today(token, query.get("date")))
        if parts[:1] == ["calendar"] and method == "GET":
            return self._status(self.backend.calendar_summary(token, query.get("from", "2026-07-01"), query.get("to", "2026-07-31")))
        if parts[:1] == ["analytics"]:
            return self._analytics(method, parts[1:], query, token)
        return 404, err("NOT_FOUND", "Route not found")

    def _auth(self, method: str, parts: list[str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if parts == ["register"] and method == "POST":
            return self._status(self.backend.register(payload["email"], payload["password"], payload["displayName"]), created=True)
        if parts == ["login"] and method == "POST":
            return self._status(self.backend.login(payload["email"], payload["password"]))
        if parts == ["me"] and method == "GET":
            return self._status(self.backend.me(token))
        if parts == ["logout"] and method == "POST":
            return 200, {"success": True, "data": True}
        if parts == ["refresh"] and method == "POST":
            return 200, {"success": True, "data": {"accessToken": payload.get("refreshToken")}}
        if parts == ["change-password"] and method == "POST":
            return 200, {"success": True, "data": True}
        return 404, err("NOT_FOUND", "Route not found")

    def _goals(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_goals(token, query.get("activeOnly") == "true"))
        if not parts and method == "POST":
            return self._status(self.backend.create_goal(token, payload), created=True)
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_goal(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_goal(token, parts[0]))
        return 404, err("NOT_FOUND", "Route not found")

    def _routines(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_routines(token, query.get("activeOnly") == "true"))
        if not parts and method == "POST":
            return self._status(self.backend.create_routine(token, payload), created=True)
        if parts == ["seed", "sazid-default"] and method == "POST":
            return self._status(self.backend.seed_sazid_default_routine(token, bool(payload.get("overwriteExisting"))), created=True)
        if parts == ["active"] and method == "GET":
            return self._status(self.backend.get_active_routine(token))
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_routine(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_routine(token, parts[0]))
        if len(parts) == 2 and parts[1] == "days" and method == "POST":
            return self._status(self.backend.add_routine_day(token, parts[0], payload), created=True)
        return 404, err("NOT_FOUND", "Route not found")

    def _routine_days(self, method: str, parts: list[str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_routine_day(token, parts[0], payload))
        if len(parts) == 2 and parts[1] == "exercises" and method == "POST":
            return self._status(self.backend.add_routine_exercise(token, parts[0], payload), created=True)
        return 404, err("NOT_FOUND", "Route not found")

    def _routine_exercises(self, method: str, parts: list[str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_routine_exercise(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_routine_exercise(token, parts[0]))
        return 404, err("NOT_FOUND", "Route not found")

    def _workouts(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if parts == ["start"] and method == "POST":
            return self._status(self.backend.start_workout(token, payload), created=True)
        if parts == ["today"] and method == "GET":
            return self._status(self.backend.dashboard_today(token, query.get("date")))
        if not parts and method == "GET":
            return self._status(self.backend.list_workouts(token, query))
        if len(parts) == 1 and method == "GET":
            return self._status(self.backend.get_workout(token, parts[0]))
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_workout(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_workout(token, parts[0]))
        if len(parts) == 2 and parts[1] == "complete" and method == "POST":
            return self._status(self.backend.complete_workout(token, parts[0]))
        if len(parts) == 2 and parts[1] == "exercise-logs" and method == "POST":
            return self._status(self.backend.add_extra_exercise_log(token, parts[0], payload), created=True)
        return 404, err("NOT_FOUND", "Route not found")

    def _exercise_logs(self, method: str, parts: list[str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_exercise_log(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_exercise_log(token, parts[0]))
        if len(parts) == 2 and parts[1] == "replace" and method == "POST":
            return self._status(self.backend.replace_exercise_log(token, parts[0], payload), created=True)
        return 404, err("NOT_FOUND", "Route not found")

    def _food_items(self, method: str, query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if method == "GET":
            return self._status(self.backend.list_food_items(token, query))
        if method == "POST":
            return self._status(self.backend.create_food_item(token, payload), created=True)
        return 404, err("NOT_FOUND", "Route not found")

    def _meal_templates(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_meal_templates(token, query))
        if not parts and method == "POST":
            return self._status(self.backend.create_meal_template(token, payload), created=True)
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_meal_template(token, parts[0], payload))
        return 404, err("NOT_FOUND", "Route not found")

    def _meal_logs(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_meal_logs(token, query))
        if not parts and method == "POST":
            return self._status(self.backend.create_meal_log(token, payload), created=True)
        if len(parts) == 2 and parts[0] == "from-template" and method == "POST":
            return self._status(self.backend.create_meal_log_from_template(token, parts[1], payload), created=True)
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_meal_log(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_meal_log(token, parts[0]))
        return 404, err("NOT_FOUND", "Route not found")

    def _cardio_logs(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if parts == ["weekly-summary"] and method == "GET":
            return self._status(self.backend.weekly_cardio_summary(token, query["weekStart"]))
        if not parts and method == "GET":
            return self._status(self.backend.list_cardio_logs(token, query))
        if not parts and method == "POST":
            return self._status(self.backend.create_cardio_log(token, payload), created=True)
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_cardio_log(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_cardio_log(token, parts[0]))
        return 404, err("NOT_FOUND", "Route not found")

    def _body_metrics(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_body_metrics(token, query))
        if not parts and method == "POST":
            return self._status(self.backend.upsert_body_metric(token, payload), created=True)
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_body_metric(token, parts[0], payload))
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_body_metric(token, parts[0]))
        return 404, err("NOT_FOUND", "Route not found")

    def _progress_photos(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_progress_photos(token, query))
        if not parts and method == "POST":
            return self._status(self.backend.create_progress_photo(token, payload), created=True)
        if len(parts) == 1 and method == "DELETE":
            return self._status(self.backend.delete_progress_photo(token, parts[0]))
        return 404, err("NOT_FOUND", "Route not found")

    def _uploads(self, method: str, parts: list[str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if parts != ["progress-photo"] or method != "POST":
            return 404, err("NOT_FOUND", "Route not found")
        content_type = payload.get("contentType", "")
        if content_type not in {"image/jpeg", "image/png", "image/webp"}:
            return 400, err("INVALID_FILE_TYPE", "Progress photos must be jpeg, png, or webp")
        raw = base64.b64decode(payload.get("contentBase64", ""), validate=True)
        max_bytes = int(os.environ.get("MAX_PROGRESS_PHOTO_BYTES", "5242880"))
        if len(raw) > max_bytes:
            return 400, err("FILE_TOO_LARGE", "Progress photo exceeds configured size limit")
        extension = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}[content_type]
        safe_name = re.sub(r"[^a-zA-Z0-9_.-]", "-", payload.get("fileName", "progress-photo"))
        stem = safe_name.rsplit(".", 1)[0]
        storage_root = os.environ.get("LOCAL_STORAGE_ROOT", "storage/uploads/progress-photos")
        os.makedirs(storage_root, exist_ok=True)
        file_name = f"{payload['logDate']}-{payload['photoType'].lower()}-{stem}{extension}"
        file_path = os.path.join(storage_root, file_name)
        with open(file_path, "wb") as output:
            output.write(raw)
        photo_payload = {
            "logDate": payload["logDate"],
            "photoType": payload["photoType"],
            "fileUrl": f"local://progress-photos/{file_name}",
            "thumbnailUrl": payload.get("thumbnailUrl"),
            "notes": payload.get("notes"),
        }
        return self._status(self.backend.create_progress_photo(token, photo_payload), created=True)
    def _checkins(self, method: str, parts: list[str], query: dict[str, str], payload: dict[str, Any], token: str) -> tuple[int, dict[str, Any]]:
        if not parts and method == "GET":
            return self._status(self.backend.list_checkins(token, query))
        if not parts and method == "POST":
            return self._status(self.backend.upsert_checkin(token, payload), created=True)
        if len(parts) == 1 and method == "PATCH":
            return self._status(self.backend.update_checkin(token, parts[0], payload))
        return 404, err("NOT_FOUND", "Route not found")

    def _analytics(self, method: str, parts: list[str], query: dict[str, str], token: str) -> tuple[int, dict[str, Any]]:
        if method != "GET" or not parts:
            return 404, err("NOT_FOUND", "Route not found")
        start = query.get("from", "2026-07-01"); end = query.get("to", "2026-07-31")
        name = parts[0]
        if name == "weight":
            return self._status(self.backend.analytics_weight(token, start, end))
        if name == "waist":
            return self._status(self.backend.analytics_waist(token, start, end))
        if name == "workouts":
            return self._status(self.backend.analytics_workouts(token, start, end))
        if name == "cardio":
            return self._status(self.backend.analytics_cardio(token, start, end))
        if name == "meals":
            return self._status(self.backend.analytics_meals(token, start, end))
        if name == "summary":
            return self._status(self.backend.analytics_summary(token, start, end))
        return 404, err("NOT_FOUND", "Route not found")

    def _status(self, response: dict[str, Any], created: bool = False) -> tuple[int, dict[str, Any]]:
        if response.get("success"):
            return (201 if created else 200), response
        code = response.get("error", {}).get("code")
        return {"UNAUTHORIZED": 401, "NOT_FOUND": 404, "CONFLICT": 409}.get(code, 400), response

    def _json_body(self, body: bytes) -> dict[str, Any]:
        if not body:
            return {}
        return json.loads(body.decode())

    def _bearer(self, headers: dict[str, str]) -> str:
        auth = headers.get("Authorization") or headers.get("authorization") or ""
        return auth.removeprefix("Bearer ").strip() if auth.startswith("Bearer ") else ""


class _Handler(BaseHTTPRequestHandler):
    api: FitnessHttpApi

    def do_GET(self) -> None:
        self._send("GET")

    def do_POST(self) -> None:
        self._send("POST")

    def do_PUT(self) -> None:
        self._send("PUT")

    def do_PATCH(self) -> None:
        self._send("PATCH")

    def do_DELETE(self) -> None:
        self._send("DELETE")

    def _send(self, method: str) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length else b""
        status, payload, headers = self.api.handle(method, self.path, dict(self.headers), body)
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(payload)


def serve(db_path: str, host: str = "127.0.0.1", port: int = 8000) -> None:
    api = FitnessHttpApi(db_path)
    handler = type("FitnessRequestHandler", (_Handler,), {"api": api})
    server = ThreadingHTTPServer((host, port), handler)
    try:
        server.serve_forever()
    finally:
        api.close()

