from app.domain import (
    ExerciseCategory,
    IntensityLevel,
    RoutineDay,
    RoutineExercise,
    RoutineTemplate,
    SourceType,
    Weekday,
)


def build_sazid_default_routine() -> RoutineTemplate:
    return RoutineTemplate(
        name="Sazid Fat-Loss + Muscle-Gain Routine v1",
        starts_on_weekday=Weekday.SATURDAY,
        is_active=True,
        version=1,
        notes="Seeded Saturday-first routine for fat loss and muscle gain.",
        days=(
            _day(
                Weekday.SATURDAY,
                "Full Body Strength + Heavy Legs",
                IntensityLevel.HIGH,
                1,
                [
                    _cardio("Treadmill Walk Warm-up", "8-10 min", "Speed 4.8-5.3, incline 2-5", SourceType.ADDED),
                    _strength("Hack Squat", "4", "8-10", "Heavy, controlled", SourceType.ORIGINAL),
                    _strength("Leg Press - High Foot Placement", "4", "10-12", "Heavy, no ego lifting", SourceType.ORIGINAL),
                    _strength("Calf Raise", "4", "12-20", "Full stretch", SourceType.ORIGINAL),
                    _strength("Dumbbell Bench Press", "4", "8-12", "Main chest press", SourceType.ORIGINAL),
                    _strength("T-Bar Row - Close Grip", "4", "8-12", "Main back row", SourceType.ORIGINAL),
                    _strength("Smith Incline Press", "3", "8-12", "Upper chest", SourceType.ORIGINAL),
                    _strength("Single Seated Row", "3", "10-12", "Controlled squeeze", SourceType.ORIGINAL),
                    _strength("V-Bar Pushdown", "3", "10-15", "Triceps", SourceType.ORIGINAL),
                    _strength("Barbell Curl", "3", "10-12", "Biceps", SourceType.ORIGINAL),
                    _cardio("Cross Trainer", "15 min", "Moderate", SourceType.ADDED),
                    _cardio("Cycling", "20-25 min", "Easy-moderate; no running", SourceType.ADDED),
                    _mobility("Easy Walk + Stretching", "5-10 min", "Cool-down", SourceType.ADDED),
                ],
            ),
            _day(
                Weekday.SUNDAY,
                "Full Body Hypertrophy + Conditioning",
                IntensityLevel.HIGH,
                2,
                [
                    _cardio("Treadmill Walk Warm-up", "8-10 min", "Speed 4.8-5.3, incline 2-5", SourceType.ADDED),
                    _strength("Free Lunges", "3", "10 each leg", "Moderate, clean form", SourceType.ORIGINAL),
                    _strength("Leg Extension", "3", "12-15", "Quad pump", SourceType.ORIGINAL),
                    _strength("Pull Up / Assisted Pull Up", "3", "max controlled", "No swinging", SourceType.ORIGINAL),
                    _strength("Cross Pulldown", "3-4", "8-12", "Lats", SourceType.ORIGINAL),
                    _strength("Dumbbell Military Press", "4", "8-12", "Shoulder strength", SourceType.ORIGINAL),
                    _strength("Side Raise", "4", "12-15", "Shoulder width", SourceType.ORIGINAL),
                    _strength("Low Cable Cross", "3", "12-15", "Chest isolation", SourceType.ORIGINAL),
                    _strength("EZ-Bar Skull Crusher", "3", "10-12", "Triceps", SourceType.ORIGINAL),
                    _strength("Rope Hammer Curl", "3", "10-12", "Biceps/forearm", SourceType.ORIGINAL),
                    _core("Weighted Decline Crunch", "3", "15", "Controlled core", SourceType.ORIGINAL),
                    _core("Hanging Leg Raise", "4", "10", "No swinging", SourceType.ORIGINAL),
                    _cardio("Cross Trainer", "15-20 min", "Moderate", SourceType.ADDED),
                    _cardio("Cycling", "15-20 min", "Moderate", SourceType.ADDED),
                    _cardio("Incline Walk", "10 min", "Speed 5.0-5.6, incline 6-10", SourceType.ADDED),
                ],
            ),
            _day(
                Weekday.MONDAY,
                "Chest + Triceps B",
                IntensityLevel.MODERATE,
                3,
                [
                    _cardio("Treadmill Walk Warm-up", "7-10 min", "Easy", SourceType.ADDED),
                    _strength("Push Up", "3", "max controlled", "Chest activation", SourceType.ORIGINAL),
                    _strength("Dumbbell Decline Press", "4", "8-12", "Lower chest", SourceType.ORIGINAL),
                    _strength("Cable Cross", "3", "12-15", "Chest squeeze", SourceType.ORIGINAL),
                    _strength("Dumbbell Bench Press - Lighter", "3", "10-12", "Volume, not max", SourceType.MODIFIED),
                    _strength("Cable Reverse Pushdown", "3", "12-15", "Triceps detail", SourceType.ORIGINAL),
                    _strength("Dumbbell Tricep Extension", "3", "10-12", "Long head triceps", SourceType.ORIGINAL),
                    _cardio("Cross Trainer", "10-12 min", "Moderate", SourceType.ADDED),
                    _cardio("Cycling", "10-15 min", "Moderate", SourceType.ADDED),
                    _mobility("Easy Walk", "5 min", "Cool-down", SourceType.ADDED),
                ],
            ),
            _day(
                Weekday.TUESDAY,
                "Back + Biceps B",
                IntensityLevel.MODERATE,
                4,
                [
                    _cardio("Treadmill Walk Warm-up", "7-10 min", "Easy", SourceType.ADDED),
                    _strength("Reverse Pulldown", "4", "8-12", "Back width", SourceType.ORIGINAL),
                    _strength("Arm Pulldown", "3", "12-15", "Lats isolation", SourceType.ORIGINAL),
                    _strength("Single Seated Row - Lighter", "3", "10-12", "Controlled", SourceType.MODIFIED),
                    _strength("T-Bar Row Close Grip - Lighter", "3", "10-12", "Back thickness", SourceType.MODIFIED),
                    _strength("Incline Dumbbell Curl", "3", "10-12", "Biceps stretch", SourceType.ORIGINAL),
                    _strength("Concentration Curl", "3", "12-15", "Biceps isolation", SourceType.ORIGINAL),
                    _cardio("Cross Trainer", "10-15 min", "Moderate", SourceType.ADDED),
                    _cardio("Cycling", "10-15 min", "Moderate", SourceType.ADDED),
                    _mobility("Easy Walk", "5 min", "Cool-down", SourceType.ADDED),
                ],
            ),
            _day(
                Weekday.WEDNESDAY,
                "Shoulders + Traps + Core",
                IntensityLevel.MODERATE,
                5,
                [
                    _cardio("Treadmill Walk Warm-up", "7-10 min", "Easy", SourceType.ADDED),
                    _strength("Dumbbell Military Press - Moderate", "3", "10-12", "Not max; already done Sunday", SourceType.MODIFIED),
                    _strength("Side Raise", "4", "12-15", "Controlled", SourceType.ORIGINAL),
                    _strength("EZ-Bar Front Raise", "3", "10-12", "Front delts", SourceType.ORIGINAL),
                    _strength("Pec Deck Fly", "3", "12-15", "Chest accessory/rear control if machine allows", SourceType.ORIGINAL),
                    _strength("Smith Bar Shrug", "4", "10-15", "Traps", SourceType.ORIGINAL),
                    _core("Trimmer", "3", "1 min", "Core/rotation", SourceType.ORIGINAL),
                    _core("Plank Twist", "3", "1 min", "Core control", SourceType.ORIGINAL),
                    _core("Knee Tuck", "3", "15", "Lower abs", SourceType.ORIGINAL),
                    _cardio("Cross Trainer", "10-12 min", "Moderate", SourceType.ADDED),
                    _cardio("Cycling", "12-15 min", "Moderate", SourceType.ADDED),
                    _mobility("Easy Walk", "5 min", "Cool-down", SourceType.ADDED),
                ],
            ),
            _day(
                Weekday.THURSDAY,
                "Light Full Body + Fat-Loss Cardio",
                IntensityLevel.MODERATE,
                6,
                [
                    _cardio("Treadmill Walk Warm-up", "7-10 min", "Easy", SourceType.ADDED),
                    _strength("Leg Extension - Light", "2", "15", "Blood flow, not heavy", SourceType.MODIFIED),
                    _strength("Calf Raise - Light", "2-3", "15-20", "Controlled", SourceType.MODIFIED),
                    _strength("Push Up", "2", "controlled reps", "Stop before failure", SourceType.ORIGINAL),
                    _strength("Cross Pulldown - Light", "3", "12", "Easy-moderate", SourceType.MODIFIED),
                    _strength("Low Cable Cross - Light", "2-3", "15", "Pump only", SourceType.MODIFIED),
                    _strength("Arm Pulldown - Light", "2-3", "15", "Pump only", SourceType.MODIFIED),
                    _strength("Cable Reverse Pushdown - Light", "2-3", "15", "Pump only", SourceType.MODIFIED),
                    _strength("Rope Hammer Curl - Light", "2-3", "12-15", "Pump only", SourceType.MODIFIED),
                    _cardio("Cross Trainer", "15 min", "Moderate", SourceType.ADDED),
                    _cardio("Cycling", "15-20 min", "Moderate", SourceType.ADDED),
                    _mobility("Easy Walk", "5 min", "Cool-down", SourceType.ADDED),
                ],
            ),
            _day(
                Weekday.FRIDAY,
                "Recovery + Abs + Light Cardio",
                IntensityLevel.LOW,
                7,
                [
                    _cardio("Easy Treadmill Walk", "10-15 min", "Speed 4.5-5.0, incline 0-3", SourceType.ADDED),
                    _core("Weighted Decline Crunch - Light", "2", "15", "Not heavy", SourceType.MODIFIED),
                    _core("Hanging Leg Raise - Controlled", "2", "10", "No swinging", SourceType.MODIFIED),
                    _core("Trimmer", "2-3", "1 min", "Controlled", SourceType.ORIGINAL),
                    _core("Plank Twist", "2-3", "1 min", "Controlled", SourceType.ORIGINAL),
                    _core("Knee Tuck", "2-3", "15", "Controlled", SourceType.ORIGINAL),
                    _cardio("Cross Trainer - Easy", "10-12 min", "Low intensity", SourceType.ADDED),
                    _cardio("Cycling - Easy", "10-15 min", "Low intensity", SourceType.ADDED),
                    _mobility("Stretching / Mobility", "15-20 min", "Recovery priority", SourceType.ADDED),
                ],
            ),
        ),
    )


def _day(
    weekday: Weekday,
    focus: str,
    intensity_level: IntensityLevel,
    sort_order: int,
    exercises: list[RoutineExercise],
) -> RoutineDay:
    return RoutineDay(
        weekday=weekday,
        focus=focus,
        intensity_level=intensity_level,
        sort_order=sort_order,
        exercises=tuple(
            RoutineExercise(
                order_index=index,
                exercise_name=exercise.exercise_name,
                category=exercise.category,
                source_type=exercise.source_type,
                planned_sets=exercise.planned_sets,
                planned_reps=exercise.planned_reps,
                planned_duration_min=exercise.planned_duration_min,
                notes=exercise.notes,
            )
            for index, exercise in enumerate(exercises, start=1)
        ),
    )


def _strength(
    name: str,
    sets: str,
    reps: str,
    notes: str,
    source_type: SourceType,
) -> RoutineExercise:
    return RoutineExercise(
        order_index=0,
        exercise_name=name,
        category=ExerciseCategory.STRENGTH,
        source_type=source_type,
        planned_sets=sets,
        planned_reps=reps,
        notes=notes,
    )


def _core(
    name: str,
    sets: str,
    reps: str,
    notes: str,
    source_type: SourceType,
) -> RoutineExercise:
    return RoutineExercise(
        order_index=0,
        exercise_name=name,
        category=ExerciseCategory.CORE,
        source_type=source_type,
        planned_sets=sets,
        planned_reps=reps,
        notes=notes,
    )


def _cardio(
    name: str,
    duration: str,
    notes: str,
    source_type: SourceType,
) -> RoutineExercise:
    return RoutineExercise(
        order_index=0,
        exercise_name=name,
        category=ExerciseCategory.CARDIO,
        source_type=source_type,
        planned_duration_min=duration,
        notes=notes,
    )


def _mobility(
    name: str,
    duration: str,
    notes: str,
    source_type: SourceType,
) -> RoutineExercise:
    return RoutineExercise(
        order_index=0,
        exercise_name=name,
        category=ExerciseCategory.MOBILITY,
        source_type=source_type,
        planned_duration_min=duration,
        notes=notes,
    )
