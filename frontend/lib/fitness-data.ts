export type Status = "DONE" | "PARTIAL" | "SKIPPED" | "PENDING" | "REPLACED";
export type Intensity = "LOW" | "MODERATE" | "HIGH";

export const week = [
  { day: "Sat", date: "Jul 4", status: "DONE" as Status },
  { day: "Sun", date: "Jul 5", status: "PARTIAL" as Status },
  { day: "Mon", date: "Jul 6", status: "PENDING" as Status },
  { day: "Tue", date: "Jul 7", status: "PENDING" as Status },
  { day: "Wed", date: "Jul 8", status: "PENDING" as Status },
  { day: "Thu", date: "Jul 9", status: "PENDING" as Status },
  { day: "Fri", date: "Jul 10", status: "PENDING" as Status },
];

export const todayWorkout = {
  focus: "Full Body Strength + Heavy Legs",
  date: "Saturday, Jul 4",
  intensity: "HIGH" as Intensity,
  exercises: [
    { name: "Treadmill Walk Warm-up", planned: "8-10 min", status: "DONE" as Status, category: "CARDIO", source: "ADDED" },
    { name: "Hack Squat", planned: "4 x 8-10", status: "DONE" as Status, category: "STRENGTH", source: "ORIGINAL" },
    { name: "Leg Press - High Foot Placement", planned: "4 x 10-12", status: "PARTIAL" as Status, category: "STRENGTH", source: "ORIGINAL" },
    { name: "Calf Raise", planned: "4 x 12-20", status: "PENDING" as Status, category: "STRENGTH", source: "ORIGINAL" },
    { name: "Dumbbell Bench Press", planned: "4 x 8-12", status: "PENDING" as Status, category: "STRENGTH", source: "ORIGINAL" },
    { name: "T-Bar Row - Close Grip", planned: "4 x 8-12", status: "PENDING" as Status, category: "STRENGTH", source: "ORIGINAL" },
    { name: "Cross Trainer", planned: "15 min", status: "PENDING" as Status, category: "CARDIO", source: "ADDED" },
  ],
};

export const routineDays = [
  { weekday: "SAT", focus: "Full Body Strength + Heavy Legs", intensity: "HIGH" as Intensity, count: 13, source: "Mixed" },
  { weekday: "SUN", focus: "Full Body Hypertrophy + Conditioning", intensity: "HIGH" as Intensity, count: 15, source: "Mixed" },
  { weekday: "MON", focus: "Chest + Triceps B", intensity: "MODERATE" as Intensity, count: 10, source: "Mixed" },
  { weekday: "TUE", focus: "Back + Biceps B", intensity: "MODERATE" as Intensity, count: 10, source: "Mixed" },
  { weekday: "WED", focus: "Shoulders + Traps + Core", intensity: "MODERATE" as Intensity, count: 12, source: "Mixed" },
  { weekday: "THU", focus: "Light Full Body + Fat-Loss Cardio", intensity: "MODERATE" as Intensity, count: 12, source: "Mixed" },
  { weekday: "FRI", focus: "Recovery + Abs + Light Cardio", intensity: "LOW" as Intensity, count: 9, source: "Mixed" },
];

export const meals = [
  { type: "BREAKFAST", plan: "Eggs, roti, black coffee", actual: "2 eggs, 1 roti", status: "DONE" as Status },
  { type: "LUNCH", plan: "Rice, fish, dal, vegetables", actual: "Not logged", status: "PENDING" as Status },
  { type: "DINNER", plan: "Chicken, vegetables, roti", actual: "Not logged", status: "PENDING" as Status },
  { type: "DRINK", plan: "Water + black coffee", actual: "1 coffee", status: "PARTIAL" as Status },
];

export const metrics = [
  { label: "Current weight", value: "104.4", unit: "kg", delta: "-0.6 kg / 7d" },
  { label: "Waist", value: "39.5", unit: "in", delta: "-0.5 in / 7d" },
  { label: "Cardio", value: "40", unit: "min", delta: "27% weekly target" },
  { label: "Consistency", value: "72", unit: "%", delta: "workout weighted" },
];

export const calendarDays = Array.from({ length: 31 }, (_, index) => {
  const statuses: Status[] = ["DONE", "PARTIAL", "PENDING", "SKIPPED", "REPLACED"];
  return { day: index + 1, status: statuses[index % statuses.length] };
});
