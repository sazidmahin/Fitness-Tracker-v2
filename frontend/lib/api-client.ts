import { meals, metrics, todayWorkout, week } from "@/lib/fitness-data";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL;
const DEMO_TOKEN = process.env.NEXT_PUBLIC_DEMO_ACCESS_TOKEN;

type ApiEnvelope<T> = { success: true; data: T } | { success: false; error: { code: string; message: string; details?: unknown } };

async function apiGet<T>(path: string, fallback: T): Promise<T> {
  if (!API_BASE_URL || !DEMO_TOKEN) return fallback;
  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      headers: { Authorization: `Bearer ${DEMO_TOKEN}` },
      cache: "no-store",
    });
    if (!response.ok) return fallback;
    const payload = (await response.json()) as ApiEnvelope<T>;
    return payload.success ? payload.data : fallback;
  } catch {
    return fallback;
  }
}

export async function getDashboardToday() {
  return apiGet("/api/v1/dashboard/today", {
    weight: { weightKg: Number(metrics[0].value), logDate: "2026-07-04" },
    workout: { focus: todayWorkout.focus, exerciseLogs: todayWorkout.exercises },
    meals,
    cardio: { totalMinutes: Number(metrics[2].value), minutesByType: { CYCLING: 25, CROSS_TRAINER: 15 } },
    week,
  });
}

export async function getTodayWorkout() {
  const data = await apiGet("/api/v1/workouts/today", {
    focus: todayWorkout.focus,
    sessionDate: todayWorkout.date,
    exerciseLogs: todayWorkout.exercises.map((exercise, index) => ({
      id: String(index + 1),
      exerciseName: exercise.name,
      planned: exercise.planned,
      status: exercise.status,
      category: exercise.category,
      sourceType: exercise.source,
    })),
  });
  return data;
}

export async function getActiveRoutine() {
  return apiGet("/api/v1/routines/active", null);
}
