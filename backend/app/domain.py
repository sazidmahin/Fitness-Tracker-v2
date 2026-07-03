from dataclasses import dataclass
from enum import Enum


class Weekday(str, Enum):
    SATURDAY = "SATURDAY"
    SUNDAY = "SUNDAY"
    MONDAY = "MONDAY"
    TUESDAY = "TUESDAY"
    WEDNESDAY = "WEDNESDAY"
    THURSDAY = "THURSDAY"
    FRIDAY = "FRIDAY"


class SourceType(str, Enum):
    ORIGINAL = "ORIGINAL"
    ADDED = "ADDED"
    MODIFIED = "MODIFIED"


class CompletionStatus(str, Enum):
    PENDING = "PENDING"
    DONE = "DONE"
    SKIPPED = "SKIPPED"
    PARTIAL = "PARTIAL"
    REPLACED = "REPLACED"


class ExerciseCategory(str, Enum):
    STRENGTH = "STRENGTH"
    CARDIO = "CARDIO"
    CORE = "CORE"
    MOBILITY = "MOBILITY"
    RECOVERY = "RECOVERY"


class IntensityLevel(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"


class GoalType(str, Enum):
    WEIGHT = "WEIGHT"
    WAIST = "WAIST"
    CARDIO_MINUTES = "CARDIO_MINUTES"
    WORKOUT_COMPLETION = "WORKOUT_COMPLETION"
    PROTEIN = "PROTEIN"
    STEPS = "STEPS"


class MealType(str, Enum):
    BREAKFAST = "BREAKFAST"
    LUNCH = "LUNCH"
    DINNER = "DINNER"
    SNACK = "SNACK"
    DRINK = "DRINK"


class SkipReason(str, Enum):
    PAIN = "PAIN"
    TIME = "TIME"
    MACHINE_BUSY = "MACHINE_BUSY"
    FATIGUE = "FATIGUE"
    ILLNESS = "ILLNESS"
    TRAVEL = "TRAVEL"
    OTHER = "OTHER"


@dataclass(frozen=True)
class RoutineExercise:
    order_index: int
    exercise_name: str
    category: ExerciseCategory
    source_type: SourceType
    planned_sets: str | None = None
    planned_reps: str | None = None
    planned_duration_min: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class RoutineDay:
    weekday: Weekday
    focus: str
    intensity_level: IntensityLevel
    sort_order: int
    exercises: tuple[RoutineExercise, ...]


@dataclass(frozen=True)
class RoutineTemplate:
    name: str
    starts_on_weekday: Weekday
    is_active: bool
    version: int
    notes: str
    days: tuple[RoutineDay, ...]
