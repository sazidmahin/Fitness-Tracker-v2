import hashlib
import hmac
import secrets
import sqlite3
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from app.domain import CompletionStatus
from app.seed_routine import build_sazid_default_routine


def ok(data: Any = None, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    response = {"success": True, "data": data}
    if meta is not None:
        response["meta"] = meta
    return response


def err(code: str, message: str, details: Any = None) -> dict[str, Any]:
    return {"success": False, "error": {"code": code, "message": message, "details": details}}


class FitnessBackend:
    def __init__(self, db_path: str):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._migrate()

    def close(self) -> None:
        self.conn.close()

    def register(self, email: str, password: str, display_name: str) -> dict[str, Any]:
        if self._one("select id from users where email = ?", (email.lower(),)):
            return err("CONFLICT", "Email already registered")
        user_id = self._id(); now = self._now()
        self.conn.execute("insert into users(id,email,password_hash,display_name,created_at,updated_at) values (?,?,?,?,?,?)", (user_id, email.lower(), self._hash_password(password), display_name, now, now))
        token = self._issue_token(user_id, "ACCESS")
        refresh = self._issue_token(user_id, "REFRESH")
        self.conn.commit()
        return ok({"user": self._user(user_id), "accessToken": token, "refreshToken": refresh})

    def login(self, email: str, password: str) -> dict[str, Any]:
        row = self._one("select * from users where email = ? and deleted_at is null", (email.lower(),))
        if not row or not self._verify_password(password, row["password_hash"]):
            return err("UNAUTHORIZED", "Invalid email or password")
        token = self._issue_token(row["id"], "ACCESS")
        refresh = self._issue_token(row["id"], "REFRESH")
        self.conn.commit()
        return ok({"user": self._user(row["id"]), "accessToken": token, "refreshToken": refresh})

    def me(self, token: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        return ok({"user": self._user(user_id), "profile": self.get_profile(token)["data"]})

    def upsert_profile(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        existing = self._one("select id from user_profiles where user_id=?", (user_id,))
        profile_id = existing["id"] if existing else self._id()
        self.conn.execute("""
            insert into user_profiles(id,user_id,gender,age,height_cm,timezone,weight_unit,length_unit,notes,updated_at)
            values (?,?,?,?,?,?,?,?,?,?)
            on conflict(user_id) do update set gender=excluded.gender, age=excluded.age,
            height_cm=excluded.height_cm, timezone=excluded.timezone, weight_unit=excluded.weight_unit,
            length_unit=excluded.length_unit, notes=excluded.notes, updated_at=excluded.updated_at
            """, (profile_id, user_id, payload.get("gender"), payload.get("age"), payload.get("heightCm"), payload.get("timezone", "Asia/Dhaka"), payload.get("weightUnit", "KG"), payload.get("lengthUnit", "IN"), payload.get("notes"), self._now()))
        self.conn.commit()
        return self.get_profile(token)

    def get_profile(self, token: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        row = self._one("select * from user_profiles where user_id=?", (user_id,))
        return ok(self._profile(row) if row else None)

    def create_goal(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        goal_id = self._id(); now = self._now()
        self.conn.execute("insert into fitness_goals(id,user_id,goal_type,target_value,current_start_value,target_date,is_active,created_at,updated_at) values (?,?,?,?,?,?,1,?,?)", (goal_id, user_id, payload["goalType"], payload.get("targetValue"), payload.get("currentStartValue"), payload.get("targetDate"), now, now))
        self.conn.commit()
        return ok(self._goal(self._one("select * from fitness_goals where id=?", (goal_id,))))

    def list_goals(self, token: str, active_only: bool = False) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        sql = "select * from fitness_goals where user_id=?" + (" and is_active=1" if active_only else "") + " order by created_at"
        return ok([self._goal(row) for row in self._all(sql, (user_id,))])

    def update_goal(self, token: str, goal_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        if not self._one("select id from fitness_goals where id=? and user_id=?", (goal_id, user_id)):
            return err("NOT_FOUND", "Goal not found")
        self.conn.execute(
            "update fitness_goals set target_value=coalesce(?,target_value), current_start_value=coalesce(?,current_start_value), target_date=coalesce(?,target_date), is_active=coalesce(?,is_active), updated_at=? where id=? and user_id=?",
            (payload.get("targetValue"), payload.get("currentStartValue"), payload.get("targetDate"), None if "isActive" not in payload else int(bool(payload.get("isActive"))), self._now(), goal_id, user_id),
        )
        self.conn.commit()
        return ok(self._goal(self._one("select * from fitness_goals where id=?", (goal_id,))))

    def delete_goal(self, token: str, goal_id: str) -> dict[str, Any]:
        return self.update_goal(token, goal_id, {"isActive": False})
    def list_routines(self, token: str, active_only: bool = False) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        sql = "select * from routine_templates where user_id=?" + (" and is_active=1" if active_only else "") + " order by created_at"
        return ok([self._routine(row["id"]) for row in self._all(sql, (user_id,))])

    def create_routine(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        routine_id = self._id(); now = self._now()
        is_active = 1 if payload.get("isActive", False) else 0
        if is_active:
            self.conn.execute("update routine_templates set is_active=0, updated_at=? where user_id=?", (now, user_id))
        self.conn.execute(
            "insert into routine_templates(id,user_id,name,starts_on_weekday,is_active,version,notes,created_at,updated_at) values (?,?,?,?,?,?,?,?,?)",
            (routine_id, user_id, payload["name"], payload.get("startsOnWeekday", "SATURDAY"), is_active, payload.get("version", 1), payload.get("notes"), now, now),
        )
        self.conn.commit()
        return ok(self._routine(routine_id))

    def update_routine(self, token: str, routine_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        if not self._one("select id from routine_templates where id=? and user_id=?", (routine_id, user_id)):
            return err("NOT_FOUND", "Routine not found")
        now = self._now()
        if payload.get("isActive") is True:
            self.conn.execute("update routine_templates set is_active=0, updated_at=? where user_id=? and id<>?", (now, user_id, routine_id))
        self.conn.execute(
            """
            update routine_templates set
            name=coalesce(?,name), starts_on_weekday=coalesce(?,starts_on_weekday),
            is_active=coalesce(?,is_active), notes=coalesce(?,notes), updated_at=?
            where id=? and user_id=?
            """,
            (
                payload.get("name"),
                payload.get("startsOnWeekday"),
                None if "isActive" not in payload else int(bool(payload.get("isActive"))),
                payload.get("notes"),
                now,
                routine_id,
                user_id,
            ),
        )
        self.conn.commit()
        return ok(self._routine(routine_id))

    def delete_routine(self, token: str, routine_id: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        if not self._one("select id from routine_templates where id=? and user_id=?", (routine_id, user_id)):
            return err("NOT_FOUND", "Routine not found")
        self.conn.execute("update routine_templates set is_active=0, updated_at=? where id=?", (self._now(), routine_id))
        self.conn.commit()
        return ok(True)

    def add_routine_day(self, token: str, routine_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        if not self._one("select id from routine_templates where id=? and user_id=?", (routine_id, user_id)):
            return err("NOT_FOUND", "Routine not found")
        day_id = self._id()
        self.conn.execute(
            "insert into routine_days(id,routine_template_id,weekday,focus,intensity_level,sort_order) values (?,?,?,?,?,?)",
            (day_id, routine_id, payload["weekday"], payload["focus"], payload.get("intensityLevel", "MODERATE"), payload.get("sortOrder", 1)),
        )
        self.conn.commit()
        return ok(self._routine_day(day_id))

    def update_routine_day(self, token: str, day_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_routine_day(token, day_id):
            return err("NOT_FOUND", "Routine day not found")
        self.conn.execute(
            "update routine_days set weekday=coalesce(?,weekday), focus=coalesce(?,focus), intensity_level=coalesce(?,intensity_level), sort_order=coalesce(?,sort_order) where id=?",
            (payload.get("weekday"), payload.get("focus"), payload.get("intensityLevel"), payload.get("sortOrder"), day_id),
        )
        self.conn.commit()
        return ok(self._routine_day(day_id))

    def add_routine_exercise(self, token: str, day_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_routine_day(token, day_id):
            return err("NOT_FOUND", "Routine day not found")
        order_index = payload.get("orderIndex")
        if order_index is None:
            row = self._one("select coalesce(max(order_index),0)+1 as next_order from routine_exercises where routine_day_id=?", (day_id,))
            order_index = row["next_order"]
        exercise_id = self._id()
        self.conn.execute(
            "insert into routine_exercises(id,routine_day_id,order_index,exercise_name,category,planned_sets,planned_reps,planned_duration_min,notes,source_type) values (?,?,?,?,?,?,?,?,?,?)",
            (exercise_id, day_id, order_index, payload["exerciseName"], payload.get("category", "STRENGTH"), payload.get("plannedSets"), payload.get("plannedReps"), payload.get("durationMin") or payload.get("plannedDurationMin"), payload.get("notes"), payload.get("sourceType", "ADDED")),
        )
        self.conn.commit()
        return ok(self._routine_exercise(self._one("select * from routine_exercises where id=?", (exercise_id,))))

    def update_routine_exercise(self, token: str, exercise_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_routine_exercise(token, exercise_id):
            return err("NOT_FOUND", "Routine exercise not found")
        self.conn.execute(
            """
            update routine_exercises set order_index=coalesce(?,order_index), exercise_name=coalesce(?,exercise_name),
            category=coalesce(?,category), planned_sets=coalesce(?,planned_sets), planned_reps=coalesce(?,planned_reps),
            planned_duration_min=coalesce(?,planned_duration_min), notes=coalesce(?,notes), source_type=coalesce(?,source_type)
            where id=?
            """,
            (payload.get("orderIndex"), payload.get("exerciseName"), payload.get("category"), payload.get("plannedSets"), payload.get("plannedReps"), payload.get("durationMin") or payload.get("plannedDurationMin"), payload.get("notes"), payload.get("sourceType"), exercise_id),
        )
        self.conn.commit()
        return ok(self._routine_exercise(self._one("select * from routine_exercises where id=?", (exercise_id,))))

    def delete_routine_exercise(self, token: str, exercise_id: str) -> dict[str, Any]:
        if not self._owns_routine_exercise(token, exercise_id):
            return err("NOT_FOUND", "Routine exercise not found")
        self.conn.execute("delete from routine_exercises where id=?", (exercise_id,))
        self.conn.commit()
        return ok(True)
    def seed_sazid_default_routine(self, token: str, overwrite_existing: bool = False) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        if self._one("select id from routine_templates where user_id=? and is_active=1", (user_id,)):
            if not overwrite_existing:
                return err("CONFLICT", "Active routine already exists")
            self.conn.execute("update routine_templates set is_active=0 where user_id=?", (user_id,))
        seed = build_sazid_default_routine(); routine_id = self._id(); now = self._now()
        self.conn.execute("insert into routine_templates(id,user_id,name,starts_on_weekday,is_active,version,notes,created_at,updated_at) values (?,?,?,?,1,?,?,?,?)", (routine_id, user_id, seed.name, seed.starts_on_weekday.value, seed.version, seed.notes, now, now))
        for day in seed.days:
            day_id = self._id()
            self.conn.execute("insert into routine_days(id,routine_template_id,weekday,focus,intensity_level,sort_order) values (?,?,?,?,?,?)", (day_id, routine_id, day.weekday.value, day.focus, day.intensity_level.value, day.sort_order))
            for ex in day.exercises:
                self.conn.execute("insert into routine_exercises(id,routine_day_id,order_index,exercise_name,category,planned_sets,planned_reps,planned_duration_min,notes,source_type) values (?,?,?,?,?,?,?,?,?,?)", (self._id(), day_id, ex.order_index, ex.exercise_name, ex.category.value, ex.planned_sets, ex.planned_reps, ex.planned_duration_min, ex.notes, ex.source_type.value))
        self.conn.commit()
        return ok(self._routine(routine_id))

    def get_active_routine(self, token: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        row = self._one("select id from routine_templates where user_id=? and is_active=1", (user_id,))
        return ok(self._routine(row["id"]) if row else None)

    def start_workout(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        session_date = payload.get("date") or date.today().isoformat()
        existing = self._one("select id from workout_sessions where user_id=? and session_date=?", (user_id, session_date))
        if existing:
            return ok(self._workout(existing["id"]))
        routine_day = self._routine_day_for_date(user_id, session_date, payload.get("routineDayId"))
        if not routine_day:
            return err("NOT_FOUND", "No active routine day found")
        session_id = self._id(); now = self._now()
        self.conn.execute("insert into workout_sessions(id,user_id,routine_day_id,session_date,focus,status,started_at,created_at,updated_at) values (?,?,?,?,?,'IN_PROGRESS',?,?,?)", (session_id, user_id, routine_day["id"], session_date, routine_day["focus"], now, now, now))
        for ex in self._all("select * from routine_exercises where routine_day_id=? order by order_index", (routine_day["id"],)):
            self.conn.execute("insert into exercise_logs(id,workout_session_id,routine_exercise_id,exercise_name,status) values (?,?,?,?,?)", (self._id(), session_id, ex["id"], ex["exercise_name"], CompletionStatus.PENDING.value))
        self.conn.commit()
        return ok(self._workout(session_id))
    def update_exercise_log(self, token: str, log_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_exercise_log(token, log_id):
            return err("NOT_FOUND", "Exercise log not found")
        self.conn.execute("""
            update exercise_logs set status=coalesce(?,status), actual_sets=coalesce(?,actual_sets),
            actual_reps=coalesce(?,actual_reps), actual_weight_kg=coalesce(?,actual_weight_kg),
            actual_duration_min=coalesce(?,actual_duration_min), skip_reason=coalesce(?,skip_reason), notes=coalesce(?,notes)
            where id=?
            """, (payload.get("status"), payload.get("actualSets"), payload.get("actualReps"), payload.get("actualWeightKg"), payload.get("actualDurationMin"), payload.get("skipReason"), payload.get("notes"), log_id))
        self.conn.commit()
        return ok(self._exercise_log(self._one("select * from exercise_logs where id=?", (log_id,))))

    def add_extra_exercise_log(self, token: str, session_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_workout(token, session_id):
            return err("NOT_FOUND", "Workout session not found")
        log_id = self._id()
        self.conn.execute("insert into exercise_logs(id,workout_session_id,routine_exercise_id,exercise_name,status,actual_sets,actual_reps,actual_weight_kg,actual_duration_min,notes) values (?,?,null,?,?,?,?,?,?,?)", (log_id, session_id, payload["exerciseName"], payload.get("status", "DONE"), payload.get("actualSets"), payload.get("actualReps"), payload.get("weightKg"), payload.get("durationMin"), payload.get("notes")))
        self.conn.commit()
        return ok(self._exercise_log(self._one("select * from exercise_logs where id=?", (log_id,))))

    def replace_exercise_log(self, token: str, log_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_exercise_log(token, log_id):
            return err("NOT_FOUND", "Exercise log not found")
        self.conn.execute("update exercise_logs set exercise_name=?, status='REPLACED', actual_sets=coalesce(?,actual_sets), actual_reps=coalesce(?,actual_reps), actual_weight_kg=coalesce(?,actual_weight_kg), actual_duration_min=coalesce(?,actual_duration_min), skip_reason=?, notes=coalesce(?,notes) where id=?", (payload["replacementName"], payload.get("actualSets"), payload.get("actualReps"), payload.get("actualWeightKg"), payload.get("actualDurationMin"), payload.get("reason"), payload.get("notes"), log_id))
        self.conn.commit()
        return ok(self._exercise_log(self._one("select * from exercise_logs where id=?", (log_id,))))

    def create_food_item(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        item_id = self._id()
        self.conn.execute("insert into food_items(id,user_id,name,category,default_unit,calories_per_unit,protein_g,carbs_g,fat_g) values (?,?,?,?,?,?,?,?,?)", (item_id, user_id, payload["name"], payload.get("category"), payload.get("defaultUnit"), payload.get("caloriesPerUnit"), payload.get("proteinG"), payload.get("carbsG"), payload.get("fatG")))
        self.conn.commit()
        return ok(self._food_item(self._one("select * from food_items where id=?", (item_id,))))

    def create_meal_log(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        meal_id = self._id(); now = self._now()
        self.conn.execute("insert into meal_logs(id,user_id,log_date,meal_type,meal_time,notes,photo_url,created_at,updated_at) values (?,?,?,?,?,?,?,?,?)", (meal_id, user_id, payload["logDate"], payload["mealType"], payload.get("mealTime"), payload.get("notes"), payload.get("photoUrl"), now, now))
        for item in payload.get("items", []):
            self.conn.execute("insert into meal_log_items(id,meal_log_id,food_item_id,custom_name,quantity,unit,calories_est,protein_est) values (?,?,?,?,?,?,?,?)", (self._id(), meal_id, item.get("foodItemId"), item.get("customName"), item.get("quantity"), item.get("unit"), item.get("caloriesEst"), item.get("proteinEst")))
        self.conn.commit()
        return ok(self._meal_log(meal_id))

    def create_cardio_log(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        log_id = self._id(); now = self._now()
        self.conn.execute("insert into cardio_logs(id,user_id,workout_session_id,log_date,cardio_type,duration_min,distance_km,speed_kmh,incline,resistance,rpm,intensity_level,notes,created_at,updated_at) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (log_id, user_id, payload.get("workoutSessionId"), payload["date"], payload["cardioType"], payload.get("durationMin"), payload.get("distanceKm"), payload.get("speedKmh"), payload.get("incline"), payload.get("resistance"), payload.get("rpm"), payload.get("intensityLevel"), payload.get("notes"), now, now))
        self.conn.commit()
        return ok(self._cardio_log(self._one("select * from cardio_logs where id=?", (log_id,))))

    def weekly_cardio_summary(self, token: str, week_start: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        start = date.fromisoformat(week_start); end = start + timedelta(days=6)
        rows = self._all("select cardio_type,sum(duration_min) as total from cardio_logs where user_id=? and log_date between ? and ? group by cardio_type", (user_id, start.isoformat(), end.isoformat()))
        minutes = {row["cardio_type"]: row["total"] or 0 for row in rows}
        return ok({"weekStart": week_start, "minutesByType": minutes, "totalMinutes": sum(minutes.values()), "targetCompletion": None})

    def upsert_body_metric(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        metric_id = self._id(); now = self._now()
        self.conn.execute("""
            insert into body_metric_logs(id,user_id,log_date,weight_kg,waist_navel_in,waist_narrowest_in,chest_in,arm_in,thigh_in,notes,created_at,updated_at)
            values (?,?,?,?,?,?,?,?,?,?,?,?)
            on conflict(user_id,log_date) do update set weight_kg=excluded.weight_kg, waist_navel_in=excluded.waist_navel_in,
            waist_narrowest_in=excluded.waist_narrowest_in, chest_in=excluded.chest_in, arm_in=excluded.arm_in,
            thigh_in=excluded.thigh_in, notes=excluded.notes, updated_at=excluded.updated_at
            """, (metric_id, user_id, payload["logDate"], payload.get("weightKg"), payload.get("waistNavelIn"), payload.get("waistNarrowestIn"), payload.get("chestIn"), payload.get("armIn"), payload.get("thighIn"), payload.get("notes"), now, now))
        self.conn.commit()
        return ok(self._body_metric(self._one("select * from body_metric_logs where user_id=? and log_date=?", (user_id, payload["logDate"]))))

    def upsert_checkin(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        checkin_id = self._id(); now = self._now()
        self.conn.execute("""
            insert into daily_checkins(id,user_id,log_date,sleep_hours,energy_score,mood_score,hunger_score,pain_score,notes,created_at,updated_at)
            values (?,?,?,?,?,?,?,?,?,?,?)
            on conflict(user_id,log_date) do update set sleep_hours=excluded.sleep_hours, energy_score=excluded.energy_score,
            mood_score=excluded.mood_score, hunger_score=excluded.hunger_score, pain_score=excluded.pain_score,
            notes=excluded.notes, updated_at=excluded.updated_at
            """, (checkin_id, user_id, payload["logDate"], payload.get("sleepHours"), payload.get("energyScore"), payload.get("moodScore"), payload.get("hungerScore"), payload.get("painScore"), payload.get("notes"), now, now))
        self.conn.commit()
        return ok(self._checkin(self._one("select * from daily_checkins where user_id=? and log_date=?", (user_id, payload["logDate"]))))

    def list_workouts(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("from"):
            clauses.append("session_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("session_date<=?"); params.append(filters["to"])
        if filters.get("status"):
            clauses.append("status=?"); params.append(filters["status"])
        rows = self._all(f"select id from workout_sessions where {' and '.join(clauses)} order by session_date", tuple(params))
        return ok([self._workout(row["id"]) for row in rows])

    def get_workout(self, token: str, session_id: str) -> dict[str, Any]:
        if not self._owns_workout(token, session_id):
            return err("NOT_FOUND", "Workout session not found")
        return ok(self._workout(session_id))

    def update_workout(self, token: str, session_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_workout(token, session_id):
            return err("NOT_FOUND", "Workout session not found")
        self.conn.execute(
            "update workout_sessions set status=coalesce(?,status), started_at=coalesce(?,started_at), completed_at=coalesce(?,completed_at), notes=coalesce(?,notes), updated_at=? where id=?",
            (payload.get("status"), payload.get("startedAt"), payload.get("completedAt"), payload.get("notes"), self._now(), session_id),
        )
        self.conn.commit()
        return ok(self._workout(session_id))

    def complete_workout(self, token: str, session_id: str) -> dict[str, Any]:
        return self.update_workout(token, session_id, {"status": "COMPLETED", "completedAt": self._now()})

    def delete_workout(self, token: str, session_id: str) -> dict[str, Any]:
        if not self._owns_workout(token, session_id):
            return err("NOT_FOUND", "Workout session not found")
        self.conn.execute("delete from cardio_logs where workout_session_id=?", (session_id,))
        self.conn.execute("delete from exercise_logs where workout_session_id=?", (session_id,))
        self.conn.execute("delete from workout_sessions where id=?", (session_id,))
        self.conn.commit()
        return ok(True)

    def delete_exercise_log(self, token: str, log_id: str) -> dict[str, Any]:
        if not self._owns_exercise_log(token, log_id):
            return err("NOT_FOUND", "Exercise log not found")
        row = self._one("select routine_exercise_id from exercise_logs where id=?", (log_id,))
        if row and row["routine_exercise_id"]:
            return err("CONFLICT", "Only extra exercise logs can be deleted")
        self.conn.execute("delete from exercise_logs where id=?", (log_id,))
        self.conn.commit()
        return ok(True)

    def exercise_history(self, token: str, filters: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        clauses = ["ws.user_id=?"]; params: list[Any] = [user_id]
        if filters.get("exerciseName"):
            clauses.append("el.exercise_name=?"); params.append(filters["exerciseName"])
        if filters.get("from"):
            clauses.append("ws.session_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("ws.session_date<=?"); params.append(filters["to"])
        rows = self._all(f"select el.*, ws.session_date from exercise_logs el join workout_sessions ws on ws.id=el.workout_session_id where {' and '.join(clauses)} order by ws.session_date", tuple(params))
        data = []
        for row in rows:
            item = self._exercise_log(row)
            item["sessionDate"] = row["session_date"]
            data.append(item)
        return ok(data)

    def list_food_items(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["(user_id=? or user_id is null)"]; params: list[Any] = [user_id]
        if filters.get("q"):
            clauses.append("lower(name) like ?"); params.append(f"%{filters['q'].lower()}%")
        if filters.get("category"):
            clauses.append("category=?"); params.append(filters["category"])
        if filters.get("userOnly"):
            clauses[0] = "user_id=?"
        return ok([self._food_item(row) for row in self._all(f"select * from food_items where {' and '.join(clauses)} order by name", tuple(params))])

    def create_meal_template(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        template_id = self._id(); now = self._now()
        self.conn.execute("insert into meal_templates(id,user_id,meal_type,name,planned_time,is_active,created_at,updated_at) values (?,?,?,?,?,1,?,?)", (template_id, user_id, payload["mealType"], payload["name"], payload.get("plannedTime"), now, now))
        self._replace_meal_template_items(template_id, payload.get("items", []))
        self.conn.commit()
        return ok(self._meal_template(template_id))

    def list_meal_templates(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("mealType"):
            clauses.append("meal_type=?"); params.append(filters["mealType"])
        rows = self._all(f"select id from meal_templates where {' and '.join(clauses)} order by planned_time, name", tuple(params))
        return ok([self._meal_template(row["id"]) for row in rows])

    def update_meal_template(self, token: str, template_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_meal_template(token, template_id):
            return err("NOT_FOUND", "Meal template not found")
        self.conn.execute("update meal_templates set meal_type=coalesce(?,meal_type), name=coalesce(?,name), planned_time=coalesce(?,planned_time), is_active=coalesce(?,is_active), updated_at=? where id=?", (payload.get("mealType"), payload.get("name"), payload.get("plannedTime"), None if "isActive" not in payload else int(bool(payload.get("isActive"))), self._now(), template_id))
        if "items" in payload:
            self._replace_meal_template_items(template_id, payload.get("items", []))
        self.conn.commit()
        return ok(self._meal_template(template_id))

    def create_meal_log_from_template(self, token: str, template_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_meal_template(token, template_id):
            return err("NOT_FOUND", "Meal template not found")
        template = self._one("select * from meal_templates where id=?", (template_id,))
        items = [dict(row) for row in self._all("select food_item_id as foodItemId, custom_name as customName, quantity, unit from meal_template_items where meal_template_id=?", (template_id,))]
        return self.create_meal_log(token, {"logDate": payload["logDate"], "mealType": template["meal_type"], "mealTime": template["planned_time"], "notes": payload.get("notes"), "items": items})

    def list_meal_logs(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("date"):
            clauses.append("log_date=?"); params.append(filters["date"])
        if filters.get("from"):
            clauses.append("log_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("log_date<=?"); params.append(filters["to"])
        if filters.get("mealType"):
            clauses.append("meal_type=?"); params.append(filters["mealType"])
        rows = self._all(f"select id from meal_logs where {' and '.join(clauses)} order by log_date, meal_time", tuple(params))
        return ok([self._meal_log(row["id"]) for row in rows])

    def update_meal_log(self, token: str, meal_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_meal_log(token, meal_id):
            return err("NOT_FOUND", "Meal log not found")
        self.conn.execute("update meal_logs set log_date=coalesce(?,log_date), meal_type=coalesce(?,meal_type), meal_time=coalesce(?,meal_time), notes=coalesce(?,notes), photo_url=coalesce(?,photo_url), updated_at=? where id=?", (payload.get("logDate"), payload.get("mealType"), payload.get("mealTime"), payload.get("notes"), payload.get("photoUrl"), self._now(), meal_id))
        if "items" in payload:
            self.conn.execute("delete from meal_log_items where meal_log_id=?", (meal_id,))
            for item in payload.get("items", []):
                self.conn.execute("insert into meal_log_items(id,meal_log_id,food_item_id,custom_name,quantity,unit,calories_est,protein_est) values (?,?,?,?,?,?,?,?)", (self._id(), meal_id, item.get("foodItemId"), item.get("customName"), item.get("quantity"), item.get("unit"), item.get("caloriesEst"), item.get("proteinEst")))
        self.conn.commit()
        return ok(self._meal_log(meal_id))

    def delete_meal_log(self, token: str, meal_id: str) -> dict[str, Any]:
        if not self._owns_meal_log(token, meal_id):
            return err("NOT_FOUND", "Meal log not found")
        self.conn.execute("delete from meal_log_items where meal_log_id=?", (meal_id,))
        self.conn.execute("delete from meal_logs where id=?", (meal_id,))
        self.conn.commit()
        return ok(True)

    def list_cardio_logs(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("from"):
            clauses.append("log_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("log_date<=?"); params.append(filters["to"])
        if filters.get("cardioType"):
            clauses.append("cardio_type=?"); params.append(filters["cardioType"])
        return ok([self._cardio_log(row) for row in self._all(f"select * from cardio_logs where {' and '.join(clauses)} order by log_date", tuple(params))])

    def update_cardio_log(self, token: str, log_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_cardio_log(token, log_id):
            return err("NOT_FOUND", "Cardio log not found")
        self.conn.execute("update cardio_logs set duration_min=coalesce(?,duration_min), distance_km=coalesce(?,distance_km), speed_kmh=coalesce(?,speed_kmh), incline=coalesce(?,incline), resistance=coalesce(?,resistance), rpm=coalesce(?,rpm), intensity_level=coalesce(?,intensity_level), notes=coalesce(?,notes), updated_at=? where id=?", (payload.get("durationMin"), payload.get("distanceKm"), payload.get("speedKmh"), payload.get("incline"), payload.get("resistance"), payload.get("rpm"), payload.get("intensityLevel"), payload.get("notes"), self._now(), log_id))
        self.conn.commit()
        return ok(self._cardio_log(self._one("select * from cardio_logs where id=?", (log_id,))))

    def delete_cardio_log(self, token: str, log_id: str) -> dict[str, Any]:
        if not self._owns_cardio_log(token, log_id):
            return err("NOT_FOUND", "Cardio log not found")
        self.conn.execute("delete from cardio_logs where id=?", (log_id,))
        self.conn.commit()
        return ok(True)

    def list_body_metrics(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("from"):
            clauses.append("log_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("log_date<=?"); params.append(filters["to"])
        return ok([self._body_metric(row) for row in self._all(f"select * from body_metric_logs where {' and '.join(clauses)} order by log_date", tuple(params))])

    def update_body_metric(self, token: str, metric_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_body_metric(token, metric_id):
            return err("NOT_FOUND", "Body metric not found")
        self.conn.execute("update body_metric_logs set weight_kg=coalesce(?,weight_kg), waist_navel_in=coalesce(?,waist_navel_in), waist_narrowest_in=coalesce(?,waist_narrowest_in), chest_in=coalesce(?,chest_in), arm_in=coalesce(?,arm_in), thigh_in=coalesce(?,thigh_in), notes=coalesce(?,notes), updated_at=? where id=?", (payload.get("weightKg"), payload.get("waistNavelIn"), payload.get("waistNarrowestIn"), payload.get("chestIn"), payload.get("armIn"), payload.get("thighIn"), payload.get("notes"), self._now(), metric_id))
        self.conn.commit()
        return ok(self._body_metric(self._one("select * from body_metric_logs where id=?", (metric_id,))))

    def delete_body_metric(self, token: str, metric_id: str) -> dict[str, Any]:
        if not self._owns_body_metric(token, metric_id):
            return err("NOT_FOUND", "Body metric not found")
        self.conn.execute("delete from body_metric_logs where id=?", (metric_id,))
        self.conn.commit()
        return ok(True)

    def create_progress_photo(self, token: str, payload: dict[str, Any]) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        photo_id = self._id()
        self.conn.execute("insert into progress_photos(id,user_id,log_date,photo_type,file_url,thumbnail_url,notes) values (?,?,?,?,?,?,?)", (photo_id, user_id, payload["logDate"], payload["photoType"], payload["fileUrl"], payload.get("thumbnailUrl"), payload.get("notes")))
        self.conn.commit()
        return ok(self._progress_photo(self._one("select * from progress_photos where id=?", (photo_id,))))

    def list_progress_photos(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("from"):
            clauses.append("log_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("log_date<=?"); params.append(filters["to"])
        if filters.get("photoType"):
            clauses.append("photo_type=?"); params.append(filters["photoType"])
        return ok([self._progress_photo(row) for row in self._all(f"select * from progress_photos where {' and '.join(clauses)} order by log_date", tuple(params))])

    def delete_progress_photo(self, token: str, photo_id: str) -> dict[str, Any]:
        if not self._owns_progress_photo(token, photo_id):
            return err("NOT_FOUND", "Progress photo not found")
        self.conn.execute("delete from progress_photos where id=?", (photo_id,))
        self.conn.commit()
        return ok(True)

    def list_checkins(self, token: str, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        filters = filters or {}
        clauses = ["user_id=?"]; params: list[Any] = [user_id]
        if filters.get("from"):
            clauses.append("log_date>=?"); params.append(filters["from"])
        if filters.get("to"):
            clauses.append("log_date<=?"); params.append(filters["to"])
        return ok([self._checkin(row) for row in self._all(f"select * from daily_checkins where {' and '.join(clauses)} order by log_date", tuple(params))])

    def update_checkin(self, token: str, checkin_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._owns_checkin(token, checkin_id):
            return err("NOT_FOUND", "Check-in not found")
        self.conn.execute("update daily_checkins set sleep_hours=coalesce(?,sleep_hours), energy_score=coalesce(?,energy_score), mood_score=coalesce(?,mood_score), hunger_score=coalesce(?,hunger_score), pain_score=coalesce(?,pain_score), notes=coalesce(?,notes), updated_at=? where id=?", (payload.get("sleepHours"), payload.get("energyScore"), payload.get("moodScore"), payload.get("hungerScore"), payload.get("painScore"), payload.get("notes"), self._now(), checkin_id))
        self.conn.commit()
        return ok(self._checkin(self._one("select * from daily_checkins where id=?", (checkin_id,))))
    def dashboard_today(self, token: str, target_date: str | None = None) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        target_date = target_date or date.today().isoformat()
        weight = self._one("select * from body_metric_logs where user_id=? and log_date<=? order by log_date desc limit 1", (user_id, target_date))
        meals = self._all("select * from meal_logs where user_id=? and log_date=?", (user_id, target_date))
        workout = self._one("select id from workout_sessions where user_id=? and session_date=?", (user_id, target_date))
        week_start = (date.fromisoformat(target_date) - timedelta(days=date.fromisoformat(target_date).weekday())).isoformat()
        return ok({"date": target_date, "weight": self._body_metric(weight) if weight else None, "meals": [self._meal_log(row["id"]) for row in meals], "workout": self._workout(workout["id"]) if workout else None, "cardio": self.weekly_cardio_summary(token, week_start)["data"], "checkin": self._maybe_checkin(user_id, target_date), "warnings": []})

    def calendar_summary(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        cursor = date.fromisoformat(start); last = date.fromisoformat(end); days = []
        while cursor <= last:
            day = cursor.isoformat()
            workout = self._one("select status from workout_sessions where user_id=? and session_date=?", (user_id, day))
            meals = self._one("select count(*) as total from meal_logs where user_id=? and log_date=?", (user_id, day))["total"]
            cardio = self._one("select sum(duration_min) as total from cardio_logs where user_id=? and log_date=?", (user_id, day))["total"] or 0
            status = "DONE" if workout and meals and cardio else "PARTIAL" if workout or meals or cardio else "PENDING"
            days.append({"date": day, "status": status, "mealCount": meals, "cardioMinutes": cardio, "workoutStatus": workout["status"] if workout else None})
            cursor += timedelta(days=1)
        return ok(days)
    def analytics_weight(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        rows = self._all("select * from body_metric_logs where user_id=? and log_date between ? and ? and weight_kg is not null order by log_date", (user_id, start, end))
        points = []
        weights: list[float] = []
        for row in rows:
            weights.append(row["weight_kg"])
            window = weights[-7:]
            points.append({"date": row["log_date"], "weightKg": row["weight_kg"], "movingAverage7Day": round(sum(window) / len(window), 2)})
        return ok({"points": points, "changeKg": None if len(points) < 2 else round(points[-1]["weightKg"] - points[0]["weightKg"], 2)})

    def analytics_waist(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        rows = self._all("select * from body_metric_logs where user_id=? and log_date between ? and ? and waist_navel_in is not null order by log_date", (user_id, start, end))
        points = [{"date": row["log_date"], "waistNavelIn": row["waist_navel_in"], "waistNarrowestIn": row["waist_narrowest_in"]} for row in rows]
        return ok({"points": points, "changeIn": None if len(points) < 2 else round(points[-1]["waistNavelIn"] - points[0]["waistNavelIn"], 2)})

    def analytics_workouts(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        workouts = self._all("select id from workout_sessions where user_id=? and session_date between ? and ?", (user_id, start, end))
        logs = []
        for workout in workouts:
            logs.extend(self._all("select * from exercise_logs where workout_session_id=?", (workout["id"],)))
        planned = len(logs)
        done_weight = sum(1 for row in logs if row["status"] == "DONE") + sum(0.5 for row in logs if row["status"] == "PARTIAL")
        skipped = [row for row in logs if row["status"] == "SKIPPED"]
        frequency: dict[str, int] = {}
        for row in logs:
            frequency[row["exercise_name"]] = frequency.get(row["exercise_name"], 0) + 1
        return ok({"sessionCount": len(workouts), "plannedCount": planned, "completionRate": done_weight / planned if planned else 0, "skippedCount": len(skipped), "muscleFrequency": frequency})

    def analytics_cardio(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        rows = self._all("select cardio_type, sum(duration_min) as total from cardio_logs where user_id=? and log_date between ? and ? group by cardio_type", (user_id, start, end))
        minutes = {row["cardio_type"]: row["total"] or 0 for row in rows}
        return ok({"minutesByType": minutes, "totalMinutes": sum(minutes.values()), "weeklyTargetProgress": None})

    def analytics_meals(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        row = self._one("select count(*) as meal_count, count(distinct log_date) as logged_days from meal_logs where user_id=? and log_date between ? and ?", (user_id, start, end))
        start_date = date.fromisoformat(start); end_date = date.fromisoformat(end)
        days = (end_date - start_date).days + 1
        logged = row["logged_days"] or 0
        return ok({"mealCount": row["meal_count"] or 0, "loggedDays": logged, "loggingConsistency": logged / days if days else 0})
    def analytics_summary(self, token: str, start: str, end: str) -> dict[str, Any]:
        user_id = self._require_user(token)
        if not user_id:
            return err("UNAUTHORIZED", "Invalid token")
        weights = [self._body_metric(row) for row in self._all("select * from body_metric_logs where user_id=? and log_date between ? and ? order by log_date", (user_id, start, end))]
        cardio = self._one("select sum(duration_min) as total from cardio_logs where user_id=? and log_date between ? and ?", (user_id, start, end))["total"] or 0
        workouts = self._all("select id from workout_sessions where user_id=? and session_date between ? and ?", (user_id, start, end))
        logs = []
        for workout in workouts:
            logs.extend(self._all("select status from exercise_logs where workout_session_id=?", (workout["id"],)))
        planned = len(logs)
        done = sum(1 for row in logs if row["status"] == "DONE") + sum(0.5 for row in logs if row["status"] == "PARTIAL")
        completion = done / planned if planned else 0
        meal_days = self._one("select count(distinct log_date) as total from meal_logs where user_id=? and log_date between ? and ?", (user_id, start, end))["total"]
        consistency = round((completion * 40) + (min(cardio / 150, 1) * 25) + (min(meal_days / 7, 1) * 20) + (min(len(weights) / 7, 1) * 15), 2)
        return ok({"weight": {"points": weights, "changeKg": None if not weights else round(weights[-1]["weightKg"] - weights[0]["weightKg"], 2)}, "cardio": {"totalMinutes": cardio}, "workouts": {"completionRate": completion, "sessionCount": len(workouts)}, "meals": {"loggedDays": meal_days}, "consistencyScore": consistency})

    def _migrate(self) -> None:
        self.conn.executescript("""
        create table if not exists users (id text primary key,email text not null unique,password_hash text not null,display_name text not null,created_at text not null,updated_at text not null,deleted_at text);
        create table if not exists auth_tokens (token text primary key,user_id text not null references users(id),token_type text not null,created_at text not null);
        create table if not exists user_profiles (id text primary key,user_id text not null unique references users(id),gender text,age integer,height_cm real,timezone text,weight_unit text,length_unit text,notes text,updated_at text);
        create table if not exists fitness_goals (id text primary key,user_id text not null references users(id),goal_type text not null,target_value real,current_start_value real,target_date text,is_active integer not null,created_at text not null,updated_at text not null);
        create table if not exists routine_templates (id text primary key,user_id text not null references users(id),name text not null,starts_on_weekday text not null,is_active integer not null,version integer not null,notes text,created_at text not null,updated_at text not null);
        create table if not exists routine_days (id text primary key,routine_template_id text not null references routine_templates(id),weekday text not null,focus text not null,intensity_level text not null,sort_order integer not null);
        create table if not exists routine_exercises (id text primary key,routine_day_id text not null references routine_days(id),order_index integer not null,exercise_name text not null,category text not null,planned_sets text,planned_reps text,planned_duration_min text,notes text,source_type text not null);
        create table if not exists workout_sessions (id text primary key,user_id text not null references users(id),routine_day_id text references routine_days(id),session_date text not null,focus text,status text not null,started_at text,completed_at text,notes text,created_at text not null,updated_at text not null,unique(user_id,session_date));
        create table if not exists exercise_logs (id text primary key,workout_session_id text not null references workout_sessions(id),routine_exercise_id text references routine_exercises(id),exercise_name text not null,status text not null,actual_sets integer,actual_reps text,actual_weight_kg real,actual_duration_min real,skip_reason text,notes text);
        create table if not exists food_items (id text primary key,user_id text references users(id),name text not null,category text,default_unit text,calories_per_unit real,protein_g real,carbs_g real,fat_g real);
        create table if not exists meal_templates (id text primary key,user_id text not null references users(id),meal_type text not null,name text not null,planned_time text,is_active integer not null,created_at text not null,updated_at text not null);
        create table if not exists meal_template_items (id text primary key,meal_template_id text not null references meal_templates(id),food_item_id text references food_items(id),custom_name text,quantity real,unit text);
        create table if not exists meal_logs (id text primary key,user_id text not null references users(id),log_date text not null,meal_type text not null,meal_time text,notes text,photo_url text,created_at text not null,updated_at text not null);
        create table if not exists meal_log_items (id text primary key,meal_log_id text not null references meal_logs(id),food_item_id text references food_items(id),custom_name text,quantity real,unit text,calories_est real,protein_est real);
        create table if not exists cardio_logs (id text primary key,user_id text not null references users(id),workout_session_id text references workout_sessions(id),log_date text not null,cardio_type text not null,duration_min real,distance_km real,speed_kmh real,incline real,resistance real,rpm real,intensity_level text,notes text,created_at text not null,updated_at text not null);
        create table if not exists body_metric_logs (id text primary key,user_id text not null references users(id),log_date text not null,weight_kg real,waist_navel_in real,waist_narrowest_in real,chest_in real,arm_in real,thigh_in real,notes text,created_at text not null,updated_at text not null,unique(user_id,log_date));
        create table if not exists progress_photos (id text primary key,user_id text not null references users(id),log_date text not null,photo_type text not null,file_url text not null,thumbnail_url text,notes text);
        create table if not exists daily_checkins (id text primary key,user_id text not null references users(id),log_date text not null,sleep_hours real,energy_score integer,mood_score integer,hunger_score integer,pain_score integer,notes text,created_at text not null,updated_at text not null,unique(user_id,log_date));
        """)
        self.conn.commit()

    def _routine_day(self, day_id: str) -> dict[str, Any]:
        day = self._one("select * from routine_days where id=?", (day_id,))
        exercises = [self._routine_exercise(row) for row in self._all("select * from routine_exercises where routine_day_id=? order by order_index", (day_id,))]
        return {"id": day["id"], "weekday": day["weekday"], "focus": day["focus"], "intensityLevel": day["intensity_level"], "sortOrder": day["sort_order"], "exercises": exercises}
    def _routine(self, routine_id: str) -> dict[str, Any]:
        routine = self._one("select * from routine_templates where id=?", (routine_id,))
        days = []
        for day in self._all("select * from routine_days where routine_template_id=? order by sort_order", (routine_id,)):
            exercises = [self._routine_exercise(row) for row in self._all("select * from routine_exercises where routine_day_id=? order by order_index", (day["id"],))]
            days.append({"id": day["id"], "weekday": day["weekday"], "focus": day["focus"], "intensityLevel": day["intensity_level"], "sortOrder": day["sort_order"], "exercises": exercises})
        return {"id": routine["id"], "name": routine["name"], "startsOnWeekday": routine["starts_on_weekday"], "isActive": bool(routine["is_active"]), "version": routine["version"], "notes": routine["notes"], "days": days}

    def _workout(self, session_id: str) -> dict[str, Any]:
        row = self._one("select * from workout_sessions where id=?", (session_id,))
        logs = [self._exercise_log(log) for log in self._all("select * from exercise_logs where workout_session_id=?", (session_id,))]
        return {"id": row["id"], "sessionDate": row["session_date"], "focus": row["focus"], "status": row["status"], "startedAt": row["started_at"], "completedAt": row["completed_at"], "notes": row["notes"], "exerciseLogs": logs}

    def _routine_day_for_date(self, user_id: str, target: str, routine_day_id: str | None) -> sqlite3.Row | None:
        if routine_day_id:
            return self._one("select * from routine_days where id=?", (routine_day_id,))
        weekday = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"][date.fromisoformat(target).weekday()]
        return self._one("select rd.* from routine_days rd join routine_templates rt on rt.id=rd.routine_template_id where rt.user_id=? and rt.is_active=1 and rd.weekday=?", (user_id, weekday))

    def _replace_meal_template_items(self, template_id: str, items: list[dict[str, Any]]) -> None:
        self.conn.execute("delete from meal_template_items where meal_template_id=?", (template_id,))
        for item in items:
            self.conn.execute("insert into meal_template_items(id,meal_template_id,food_item_id,custom_name,quantity,unit) values (?,?,?,?,?,?)", (self._id(), template_id, item.get("foodItemId"), item.get("customName"), item.get("quantity"), item.get("unit")))

    def _owns_meal_template(self, token: str, template_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from meal_templates where id=? and user_id=?", (template_id, user_id)))

    def _owns_meal_log(self, token: str, meal_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from meal_logs where id=? and user_id=?", (meal_id, user_id)))

    def _owns_cardio_log(self, token: str, log_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from cardio_logs where id=? and user_id=?", (log_id, user_id)))

    def _owns_body_metric(self, token: str, metric_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from body_metric_logs where id=? and user_id=?", (metric_id, user_id)))

    def _owns_progress_photo(self, token: str, photo_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from progress_photos where id=? and user_id=?", (photo_id, user_id)))

    def _owns_checkin(self, token: str, checkin_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from daily_checkins where id=? and user_id=?", (checkin_id, user_id)))
    def _owns_routine_day(self, token: str, day_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select rd.id from routine_days rd join routine_templates rt on rt.id=rd.routine_template_id where rd.id=? and rt.user_id=?", (day_id, user_id)))

    def _owns_routine_exercise(self, token: str, exercise_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select re.id from routine_exercises re join routine_days rd on rd.id=re.routine_day_id join routine_templates rt on rt.id=rd.routine_template_id where re.id=? and rt.user_id=?", (exercise_id, user_id)))
    def _owns_workout(self, token: str, session_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select id from workout_sessions where id=? and user_id=?", (session_id, user_id)))

    def _owns_exercise_log(self, token: str, log_id: str) -> bool:
        user_id = self._require_user(token)
        return bool(user_id and self._one("select el.id from exercise_logs el join workout_sessions ws on ws.id=el.workout_session_id where el.id=? and ws.user_id=?", (log_id, user_id)))

    def _issue_token(self, user_id: str, token_type: str) -> str:
        token = secrets.token_urlsafe(32)
        self.conn.execute("insert into auth_tokens(token,user_id,token_type,created_at) values (?,?,?,?)", (token, user_id, token_type, self._now()))
        return token

    def _require_user(self, token: str) -> str | None:
        row = self._one("select user_id from auth_tokens where token=? and token_type='ACCESS'", (token,))
        return row["user_id"] if row else None

    def _hash_password(self, password: str) -> str:
        salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120000).hex()
        return f"pbkdf2_sha256${salt}${digest}"

    def _verify_password(self, password: str, stored: str) -> bool:
        _, salt, digest = stored.split("$")
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120000).hex()
        return hmac.compare_digest(check, digest)

    def _user(self, user_id: str) -> dict[str, Any]:
        row = self._one("select * from users where id=?", (user_id,))
        return {"id": row["id"], "email": row["email"], "displayName": row["display_name"]}

    def _profile(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "age": row["age"], "gender": row["gender"], "heightCm": row["height_cm"], "timezone": row["timezone"], "weightUnit": row["weight_unit"], "lengthUnit": row["length_unit"], "notes": row["notes"]}

    def _goal(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "goalType": row["goal_type"], "targetValue": row["target_value"], "currentStartValue": row["current_start_value"], "targetDate": row["target_date"], "isActive": bool(row["is_active"])}

    def _routine_exercise(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "orderIndex": row["order_index"], "exerciseName": row["exercise_name"], "category": row["category"], "plannedSets": row["planned_sets"], "plannedReps": row["planned_reps"], "plannedDurationMin": row["planned_duration_min"], "notes": row["notes"], "sourceType": row["source_type"]}

    def _exercise_log(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "routineExerciseId": row["routine_exercise_id"], "exerciseName": row["exercise_name"], "status": row["status"], "actualSets": row["actual_sets"], "actualReps": row["actual_reps"], "actualWeightKg": row["actual_weight_kg"], "actualDurationMin": row["actual_duration_min"], "skipReason": row["skip_reason"], "notes": row["notes"]}

    def _food_item(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "name": row["name"], "category": row["category"], "defaultUnit": row["default_unit"], "caloriesPerUnit": row["calories_per_unit"], "proteinG": row["protein_g"], "carbsG": row["carbs_g"], "fatG": row["fat_g"]}

    def _meal_template(self, template_id: str) -> dict[str, Any]:
        row = self._one("select * from meal_templates where id=?", (template_id,))
        items = [dict(item) for item in self._all("select id, food_item_id as foodItemId, custom_name as customName, quantity, unit from meal_template_items where meal_template_id=?", (template_id,))]
        return {"id": row["id"], "mealType": row["meal_type"], "name": row["name"], "plannedTime": row["planned_time"], "isActive": bool(row["is_active"]), "items": items}

    def _progress_photo(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "logDate": row["log_date"], "photoType": row["photo_type"], "fileUrl": row["file_url"], "thumbnailUrl": row["thumbnail_url"], "notes": row["notes"]}
    def _meal_log(self, meal_id: str) -> dict[str, Any]:
        row = self._one("select * from meal_logs where id=?", (meal_id,))
        items = [dict(item) for item in self._all("select * from meal_log_items where meal_log_id=?", (meal_id,))]
        return {"id": row["id"], "logDate": row["log_date"], "mealType": row["meal_type"], "mealTime": row["meal_time"], "notes": row["notes"], "photoUrl": row["photo_url"], "items": items}

    def _cardio_log(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "logDate": row["log_date"], "workoutSessionId": row["workout_session_id"], "cardioType": row["cardio_type"], "durationMin": row["duration_min"], "distanceKm": row["distance_km"], "speedKmh": row["speed_kmh"], "incline": row["incline"], "resistance": row["resistance"], "rpm": row["rpm"], "intensityLevel": row["intensity_level"], "notes": row["notes"]}

    def _body_metric(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "logDate": row["log_date"], "weightKg": row["weight_kg"], "waistNavelIn": row["waist_navel_in"], "waistNarrowestIn": row["waist_narrowest_in"], "chestIn": row["chest_in"], "armIn": row["arm_in"], "thighIn": row["thigh_in"], "notes": row["notes"]}

    def _checkin(self, row: sqlite3.Row) -> dict[str, Any]:
        return {"id": row["id"], "logDate": row["log_date"], "sleepHours": row["sleep_hours"], "energyScore": row["energy_score"], "moodScore": row["mood_score"], "hungerScore": row["hunger_score"], "painScore": row["pain_score"], "notes": row["notes"]}

    def _maybe_checkin(self, user_id: str, target_date: str) -> dict[str, Any] | None:
        row = self._one("select * from daily_checkins where user_id=? and log_date=?", (user_id, target_date))
        return self._checkin(row) if row else None

    def _one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        return self.conn.execute(sql, params).fetchone()

    def _all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        return list(self.conn.execute(sql, params).fetchall())

    def _id(self) -> str:
        return str(uuid.uuid4())

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()




