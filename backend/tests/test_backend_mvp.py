import unittest
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.domain import CompletionStatus, GoalType, MealType, SkipReason
from app.services import FitnessBackend


class BackendMvpTests(unittest.TestCase):
    def setUp(self):
        tmp_root = Path(__file__).resolve().parents[2] / ".tmp"
        tmp_root.mkdir(exist_ok=True)
        self.db_path = tmp_root / f"fitness-{uuid4()}.sqlite3"
        self.backend = FitnessBackend(str(self.db_path))

    def tearDown(self):
        self.backend.close()
        self.db_path.unlink(missing_ok=True)

    def register_user(self):
        result = self.backend.register("sazid@example.com", "strong-password", "Sazid")
        self.assertTrue(result["success"])
        return result["data"]["user"], result["data"]["accessToken"]

    def test_auth_profile_and_goals_flow(self):
        user, token = self.register_user()

        duplicate = self.backend.register("sazid@example.com", "strong-password", "Sazid")
        self.assertFalse(duplicate["success"])
        self.assertEqual(duplicate["error"]["code"], "CONFLICT")

        login = self.backend.login("sazid@example.com", "strong-password")
        self.assertTrue(login["success"])
        self.assertEqual(login["data"]["user"]["id"], user["id"])

        profile = self.backend.upsert_profile(
            token,
            {
                "age": 23,
                "gender": "MALE",
                "heightCm": 188,
                "timezone": "Asia/Dhaka",
                "weightUnit": "KG",
                "lengthUnit": "IN",
                "notes": "Fat loss with muscle gain.",
            },
        )
        self.assertTrue(profile["success"])
        self.assertEqual(profile["data"]["heightCm"], 188)

        goal = self.backend.create_goal(
            token,
            {
                "goalType": GoalType.WEIGHT.value,
                "targetValue": 95,
                "currentStartValue": 105,
                "targetDate": "2026-12-31",
            },
        )
        self.assertTrue(goal["success"])
        self.assertEqual(self.backend.list_goals(token)["data"][0]["goalType"], "WEIGHT")

        patched_goal = self.backend.update_goal(token, goal["data"]["id"], {"targetValue": 92, "isActive": False})
        self.assertTrue(patched_goal["success"])
        self.assertEqual(patched_goal["data"]["targetValue"], 92)
        self.assertFalse(patched_goal["data"]["isActive"])

        deleted_goal = self.backend.delete_goal(token, goal["data"]["id"])
        self.assertTrue(deleted_goal["success"])
        self.assertFalse(self.backend.list_goals(token, active_only=True)["data"])
    def test_seed_routine_start_workout_and_update_logs(self):
        _, token = self.register_user()
        seeded = self.backend.seed_sazid_default_routine(token)
        self.assertTrue(seeded["success"])
        self.assertEqual(len(seeded["data"]["days"]), 7)

        conflict = self.backend.seed_sazid_default_routine(token)
        self.assertFalse(conflict["success"])
        self.assertEqual(conflict["error"]["code"], "CONFLICT")

        workout = self.backend.start_workout(token, {"date": "2026-07-04"})
        self.assertTrue(workout["success"])
        self.assertEqual(workout["data"]["focus"], "Full Body Strength + Heavy Legs")
        self.assertEqual(len(workout["data"]["exerciseLogs"]), 13)
        first_log = workout["data"]["exerciseLogs"][0]
        self.assertEqual(first_log["status"], CompletionStatus.PENDING.value)

        updated = self.backend.update_exercise_log(
            token,
            first_log["id"],
            {
                "status": CompletionStatus.DONE.value,
                "actualDurationMin": 10,
                "notes": "Warm-up complete.",
            },
        )
        self.assertTrue(updated["success"])
        self.assertEqual(updated["data"]["status"], "DONE")

        extra = self.backend.add_extra_exercise_log(
            token,
            workout["data"]["id"],
            {"exerciseName": "Farmer Carry", "category": "STRENGTH", "actualSets": 3},
        )
        self.assertTrue(extra["success"])
        self.assertIsNone(extra["data"]["routineExerciseId"])

        replaced = self.backend.replace_exercise_log(
            token,
            workout["data"]["exerciseLogs"][1]["id"],
            {
                "replacementName": "Goblet Squat",
                "reason": SkipReason.MACHINE_BUSY.value,
                "actualSets": 3,
            },
        )
        self.assertTrue(replaced["success"])
        self.assertEqual(replaced["data"]["status"], "REPLACED")

    def test_food_cardio_metrics_dashboard_calendar_and_analytics(self):
        _, token = self.register_user()
        self.backend.seed_sazid_default_routine(token)
        workout = self.backend.start_workout(token, {"date": "2026-07-04"})["data"]

        food = self.backend.create_food_item(
            token,
            {
                "name": "Rice",
                "category": "CARB",
                "defaultUnit": "plate",
                "caloriesPerUnit": 250,
                "proteinG": 4,
                "carbsG": 55,
                "fatG": 1,
            },
        )
        self.assertTrue(food["success"])

        meal = self.backend.create_meal_log(
            token,
            {
                "logDate": "2026-07-04",
                "mealType": MealType.LUNCH.value,
                "notes": "Post workout.",
                "items": [{"foodItemId": food["data"]["id"], "quantity": 1.5, "unit": "plate"}],
            },
        )
        self.assertTrue(meal["success"])
        self.assertEqual(len(meal["data"]["items"]), 1)

        cardio = self.backend.create_cardio_log(
            token,
            {
                "date": "2026-07-04",
                "workoutSessionId": workout["id"],
                "cardioType": "CYCLING",
                "durationMin": 25,
                "intensityLevel": "MODERATE",
            },
        )
        self.assertTrue(cardio["success"])
        self.assertEqual(
            self.backend.weekly_cardio_summary(token, "2026-06-29")["data"]["totalMinutes"],
            25,
        )

        for index, weight in enumerate([105.0, 104.8, 104.6, 104.4, 104.2, 104.0, 103.8]):
            self.backend.upsert_body_metric(
                token,
                {
                    "logDate": f"2026-07-{index + 1:02d}",
                    "weightKg": weight,
                    "waistNavelIn": 40 - (index * 0.1),
                },
            )

        checkin = self.backend.upsert_checkin(
            token,
            {
                "logDate": "2026-07-04",
                "sleepHours": 7,
                "energyScore": 8,
                "moodScore": 7,
                "hungerScore": 4,
                "painScore": 2,
            },
        )
        self.assertTrue(checkin["success"])

        dashboard = self.backend.dashboard_today(token, "2026-07-04")
        self.assertTrue(dashboard["success"])
        self.assertEqual(dashboard["data"]["weight"]["weightKg"], 104.4)
        self.assertEqual(dashboard["data"]["cardio"]["totalMinutes"], 25)

        calendar = self.backend.calendar_summary(token, "2026-07-01", "2026-07-07")
        self.assertTrue(calendar["success"])
        self.assertEqual(len(calendar["data"]), 7)

        analytics = self.backend.analytics_summary(token, "2026-07-01", "2026-07-07")
        self.assertTrue(analytics["success"])
        self.assertLess(analytics["data"]["weight"]["changeKg"], 0)
        self.assertGreaterEqual(analytics["data"]["consistencyScore"], 0)


    def test_analytics_detail_contracts_use_spec_formulas(self):
        _, token = self.register_user()
        self.backend.seed_sazid_default_routine(token)
        workout = self.backend.start_workout(token, {"date": "2026-07-04"})["data"]
        logs = workout["exerciseLogs"]
        self.backend.update_exercise_log(token, logs[0]["id"], {"status": "DONE"})
        self.backend.update_exercise_log(token, logs[1]["id"], {"status": "PARTIAL"})
        self.backend.update_exercise_log(token, logs[2]["id"], {"status": "SKIPPED", "skipReason": "FATIGUE"})

        for index, weight in enumerate([105.0, 104.8, 104.6, 104.4, 104.2, 104.0, 103.8, 103.6]):
            self.backend.upsert_body_metric(
                token,
                {
                    "logDate": f"2026-07-{index + 1:02d}",
                    "weightKg": weight,
                    "waistNavelIn": 40 - (index * 0.1),
                },
            )

        self.backend.create_cardio_log(token, {"date": "2026-07-04", "cardioType": "CYCLING", "durationMin": 25})
        self.backend.create_cardio_log(token, {"date": "2026-07-05", "cardioType": "CROSS_TRAINER", "durationMin": 15})
        self.backend.create_meal_log(token, {"logDate": "2026-07-04", "mealType": "LUNCH", "items": []})
        self.backend.create_meal_log(token, {"logDate": "2026-07-05", "mealType": "DINNER", "items": []})

        weight = self.backend.analytics_weight(token, "2026-07-01", "2026-07-08")
        self.assertTrue(weight["success"])
        self.assertEqual(len(weight["data"]["points"]), 8)
        self.assertAlmostEqual(weight["data"]["points"][6]["movingAverage7Day"], 104.4)
        self.assertLess(weight["data"]["changeKg"], 0)

        waist = self.backend.analytics_waist(token, "2026-07-01", "2026-07-08")
        self.assertTrue(waist["success"])
        self.assertEqual(waist["data"]["points"][0]["waistNavelIn"], 40)

        workouts = self.backend.analytics_workouts(token, "2026-07-01", "2026-07-08")
        self.assertTrue(workouts["success"])
        self.assertEqual(workouts["data"]["skippedCount"], 1)
        self.assertAlmostEqual(workouts["data"]["completionRate"], 1.5 / len(logs))

        cardio = self.backend.analytics_cardio(token, "2026-07-01", "2026-07-08")
        self.assertTrue(cardio["success"])
        self.assertEqual(cardio["data"]["totalMinutes"], 40)
        self.assertEqual(cardio["data"]["minutesByType"]["CYCLING"], 25)

        meals = self.backend.analytics_meals(token, "2026-07-01", "2026-07-08")
        self.assertTrue(meals["success"])
        self.assertEqual(meals["data"]["loggedDays"], 2)
        self.assertEqual(meals["data"]["mealCount"], 2)

    def test_remaining_crud_contract_for_logs_templates_and_history(self):
        _, token = self.register_user()
        self.backend.seed_sazid_default_routine(token)
        workout = self.backend.start_workout(token, {"date": "2026-07-04"})["data"]
        first_log = workout["exerciseLogs"][0]

        workouts = self.backend.list_workouts(token, {"from": "2026-07-01", "to": "2026-07-07"})
        self.assertTrue(workouts["success"])
        self.assertEqual(len(workouts["data"]), 1)
        detail = self.backend.get_workout(token, workout["id"])
        self.assertTrue(detail["success"])
        patched_workout = self.backend.update_workout(token, workout["id"], {"notes": "Strong session."})
        self.assertTrue(patched_workout["success"])
        completed = self.backend.complete_workout(token, workout["id"])
        self.assertTrue(completed["success"])
        self.assertEqual(completed["data"]["status"], "COMPLETED")

        self.backend.update_exercise_log(
            token,
            first_log["id"],
            {"status": "DONE", "actualSets": 3, "actualReps": "10,10,9", "actualWeightKg": 50},
        )
        history = self.backend.exercise_history(token, {"exerciseName": first_log["exerciseName"], "from": "2026-07-01", "to": "2026-07-07"})
        self.assertTrue(history["success"])
        self.assertEqual(history["data"][0]["actualWeightKg"], 50)
        extra = self.backend.add_extra_exercise_log(token, workout["id"], {"exerciseName": "Farmer Carry"})["data"]
        deleted_extra = self.backend.delete_exercise_log(token, extra["id"])
        self.assertTrue(deleted_extra["success"])

        food = self.backend.create_food_item(token, {"name": "Egg", "category": "PROTEIN", "defaultUnit": "piece"})["data"]
        searched_food = self.backend.list_food_items(token, {"q": "eg"})
        self.assertTrue(searched_food["success"])
        self.assertEqual(searched_food["data"][0]["name"], "Egg")

        meal_template = self.backend.create_meal_template(
            token,
            {
                "mealType": "BREAKFAST",
                "name": "Egg Breakfast",
                "plannedTime": "08:00",
                "items": [{"foodItemId": food["id"], "quantity": 2, "unit": "piece"}],
            },
        )
        self.assertTrue(meal_template["success"])
        self.assertEqual(len(self.backend.list_meal_templates(token, {"mealType": "BREAKFAST"})["data"]), 1)
        updated_template = self.backend.update_meal_template(token, meal_template["data"]["id"], {"name": "Egg Breakfast v2"})
        self.assertTrue(updated_template["success"])
        templated_log = self.backend.create_meal_log_from_template(token, meal_template["data"]["id"], {"logDate": "2026-07-04"})
        self.assertTrue(templated_log["success"])
        self.assertEqual(templated_log["data"]["mealType"], "BREAKFAST")
        meal_logs = self.backend.list_meal_logs(token, {"date": "2026-07-04"})
        self.assertTrue(meal_logs["success"])
        patched_meal = self.backend.update_meal_log(token, templated_log["data"]["id"], {"notes": "Ate after cardio."})
        self.assertTrue(patched_meal["success"])
        deleted_meal = self.backend.delete_meal_log(token, templated_log["data"]["id"])
        self.assertTrue(deleted_meal["success"])

        cardio = self.backend.create_cardio_log(token, {"date": "2026-07-04", "cardioType": "CYCLING", "durationMin": 20})["data"]
        self.assertEqual(len(self.backend.list_cardio_logs(token, {"from": "2026-07-01", "to": "2026-07-07"})["data"]), 1)
        patched_cardio = self.backend.update_cardio_log(token, cardio["id"], {"durationMin": 25, "notes": "Better pace."})
        self.assertTrue(patched_cardio["success"])
        self.assertEqual(patched_cardio["data"]["durationMin"], 25)

        metric = self.backend.upsert_body_metric(token, {"logDate": "2026-07-04", "weightKg": 104.4})["data"]
        self.assertEqual(len(self.backend.list_body_metrics(token, {"from": "2026-07-01", "to": "2026-07-07"})["data"]), 1)
        patched_metric = self.backend.update_body_metric(token, metric["id"], {"waistNavelIn": 39.5})
        self.assertTrue(patched_metric["success"])
        self.assertEqual(patched_metric["data"]["waistNavelIn"], 39.5)

        photo = self.backend.create_progress_photo(
            token,
            {"logDate": "2026-07-04", "photoType": "FRONT", "fileUrl": "https://example.com/front.jpg"},
        )
        self.assertTrue(photo["success"])
        self.assertEqual(len(self.backend.list_progress_photos(token, {"from": "2026-07-01", "to": "2026-07-07"})["data"]), 1)
        self.assertTrue(self.backend.delete_progress_photo(token, photo["data"]["id"])["success"])

        checkin = self.backend.upsert_checkin(token, {"logDate": "2026-07-04", "energyScore": 8})["data"]
        self.assertEqual(len(self.backend.list_checkins(token, {"from": "2026-07-01", "to": "2026-07-07"})["data"]), 1)
        patched_checkin = self.backend.update_checkin(token, checkin["id"], {"painScore": 2, "notes": "Recovered."})
        self.assertTrue(patched_checkin["success"])
        self.assertEqual(patched_checkin["data"]["painScore"], 2)

        self.assertTrue(self.backend.delete_cardio_log(token, cardio["id"])["success"])
        self.assertTrue(self.backend.delete_body_metric(token, metric["id"])["success"])
        self.assertTrue(self.backend.delete_workout(token, workout["id"])["success"])

    def test_routine_crud_flow_preserves_active_template_rule(self):
        _, token = self.register_user()
        seeded = self.backend.seed_sazid_default_routine(token)
        self.assertTrue(seeded["success"])

        created = self.backend.create_routine(
            token,
            {
                "name": "Travel Week Routine",
                "startsOnWeekday": "SATURDAY",
                "notes": "Shorter hotel-gym routine.",
                "isActive": True,
            },
        )
        self.assertTrue(created["success"])
        self.assertTrue(created["data"]["isActive"])
        self.assertFalse(self.backend.get_active_routine(token)["data"]["id"] == seeded["data"]["id"])

        routines = self.backend.list_routines(token)
        self.assertTrue(routines["success"])
        self.assertEqual(len(routines["data"]), 2)
        self.assertEqual(len(self.backend.list_routines(token, active_only=True)["data"]), 1)

        updated = self.backend.update_routine(
            token,
            created["data"]["id"],
            {"name": "Travel Week Routine v2", "notes": "Updated.", "isActive": True},
        )
        self.assertTrue(updated["success"])
        self.assertEqual(updated["data"]["name"], "Travel Week Routine v2")

        day = self.backend.add_routine_day(
            token,
            created["data"]["id"],
            {
                "weekday": "MONDAY",
                "focus": "Hotel Full Body",
                "intensityLevel": "MODERATE",
                "sortOrder": 1,
            },
        )
        self.assertTrue(day["success"])

        patched_day = self.backend.update_routine_day(
            token,
            day["data"]["id"],
            {"focus": "Hotel Full Body + Cardio", "intensityLevel": "LOW", "sortOrder": 2},
        )
        self.assertTrue(patched_day["success"])
        self.assertEqual(patched_day["data"]["focus"], "Hotel Full Body + Cardio")

        exercise = self.backend.add_routine_exercise(
            token,
            day["data"]["id"],
            {
                "exerciseName": "Dumbbell Complex",
                "category": "STRENGTH",
                "plannedSets": "3",
                "plannedReps": "10",
                "sourceType": "ADDED",
                "notes": "Hotel gym fallback.",
            },
        )
        self.assertTrue(exercise["success"])
        self.assertEqual(exercise["data"]["orderIndex"], 1)

        patched_exercise = self.backend.update_routine_exercise(
            token,
            exercise["data"]["id"],
            {"plannedSets": "4", "plannedReps": "8", "notes": "Progressed."},
        )
        self.assertTrue(patched_exercise["success"])
        self.assertEqual(patched_exercise["data"]["plannedSets"], "4")

        deleted_exercise = self.backend.delete_routine_exercise(token, exercise["data"]["id"])
        self.assertTrue(deleted_exercise["success"])
        refreshed = self.backend.get_active_routine(token)["data"]
        self.assertEqual(refreshed["days"][0]["exercises"], [])

        archived = self.backend.delete_routine(token, created["data"]["id"])
        self.assertTrue(archived["success"])
        self.assertIsNone(self.backend.get_active_routine(token)["data"])

if __name__ == "__main__":
    unittest.main()







