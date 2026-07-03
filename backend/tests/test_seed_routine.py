import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.domain import CompletionStatus, ExerciseCategory, SourceType, Weekday
from app.seed_routine import build_sazid_default_routine


class SeedRoutineTests(unittest.TestCase):
    def test_seed_routine_metadata_matches_requirements(self):
        routine = build_sazid_default_routine()

        self.assertEqual(routine.name, "Sazid Fat-Loss + Muscle-Gain Routine v1")
        self.assertIs(routine.starts_on_weekday, Weekday.SATURDAY)
        self.assertTrue(routine.is_active)
        self.assertEqual(
            [day.weekday for day in routine.days],
            [
                Weekday.SATURDAY,
                Weekday.SUNDAY,
                Weekday.MONDAY,
                Weekday.TUESDAY,
                Weekday.WEDNESDAY,
                Weekday.THURSDAY,
                Weekday.FRIDAY,
            ],
        )

    def test_seed_routine_contains_expected_daily_volume_and_focus(self):
        routine = build_sazid_default_routine()
        by_weekday = {day.weekday: day for day in routine.days}

        self.assertEqual(by_weekday[Weekday.SATURDAY].focus, "Full Body Strength + Heavy Legs")
        self.assertEqual(
            by_weekday[Weekday.SUNDAY].focus,
            "Full Body Hypertrophy + Conditioning",
        )
        self.assertEqual(by_weekday[Weekday.FRIDAY].focus, "Recovery + Abs + Light Cardio")
        self.assertEqual(len(by_weekday[Weekday.SATURDAY].exercises), 13)
        self.assertEqual(len(by_weekday[Weekday.SUNDAY].exercises), 15)
        self.assertEqual(len(by_weekday[Weekday.FRIDAY].exercises), 9)

    def test_seed_routine_preserves_source_and_category_enums(self):
        routine = build_sazid_default_routine()
        exercises = [exercise for day in routine.days for exercise in day.exercises]

        self.assertEqual(
            {exercise.source_type for exercise in exercises},
            {SourceType.ORIGINAL, SourceType.ADDED, SourceType.MODIFIED},
        )
        self.assertGreaterEqual(
            {exercise.category for exercise in exercises},
            {
                ExerciseCategory.STRENGTH,
                ExerciseCategory.CARDIO,
                ExerciseCategory.CORE,
                ExerciseCategory.MOBILITY,
            },
        )
        self.assertEqual(CompletionStatus.PENDING.value, "PENDING")

    def test_seed_routine_ordering_is_one_based_and_stable_per_day(self):
        routine = build_sazid_default_routine()

        for day in routine.days:
            self.assertEqual(
                [exercise.order_index for exercise in day.exercises],
                list(range(1, len(day.exercises) + 1)),
            )

        saturday = routine.days[0]
        self.assertEqual(saturday.exercises[0].exercise_name, "Treadmill Walk Warm-up")
        self.assertEqual(saturday.exercises[1].exercise_name, "Hack Squat")
        self.assertEqual(saturday.exercises[-1].exercise_name, "Easy Walk + Stretching")


if __name__ == "__main__":
    unittest.main()

