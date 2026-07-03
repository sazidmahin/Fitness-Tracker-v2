import { AppShell } from "@/components/app-shell";
import { LedgerCell } from "@/components/ledger-cell";
import { getDashboardToday } from "@/lib/api-client";
import { meals as fallbackMeals, metrics, todayWorkout, week } from "@/lib/fitness-data";

export default async function DashboardPage() {
  const dashboard = await getDashboardToday();
  const mealRows = Array.isArray(dashboard.meals) && dashboard.meals.length ? dashboard.meals : fallbackMeals;
  const workout = dashboard.workout ?? { focus: todayWorkout.focus, exerciseLogs: todayWorkout.exercises };
  const exerciseRows = (workout.exerciseLogs ?? todayWorkout.exercises).slice(0, 5);
  const weightKg = dashboard.weight?.weightKg ?? metrics[0].value;
  const cardioMinutes = dashboard.cardio?.totalMinutes ?? metrics[2].value;

  return <AppShell><div className="page-head"><div><p className="eyebrow">Today overview</p><h1>Dashboard</h1></div><a className="btn btn-primary" href="/workout/today">Start session</a></div><section className="grid dashboard-grid"><div className="card"><h2>Weight ledger</h2><p className="muted">Current cut trajectory</p><div className="hero-weight">{weightKg} kg</div><p className="data" style={{ color: "var(--status-done)" }}>Latest logged value</p><div className="ledger-row" style={{ marginTop: 20 }}>{week.map(day => <LedgerCell key={day.day} status={day.status} label={`${day.day} ${day.date}`} />)}</div></div><div className="card"><h2>Today's training</h2><p className="muted">{workout.focus}</p>{exerciseRows.map((item: any) => <div className="status-line" key={item.id ?? item.exerciseName ?? item.name}><span>{item.exerciseName ?? item.name}</span><span className="data">{item.planned ?? item.plannedReps ?? item.status}</span></div>)}</div></section><section className="grid metric-grid" style={{ marginTop: 16 }}>{metrics.map(metric => <div className="card" key={metric.label}><p className="muted">{metric.label}</p><div><span className="metric-value">{metric.label === "Cardio" ? cardioMinutes : metric.value}</span> <span className="data">{metric.unit}</span></div><p className="data muted">{metric.delta}</p></div>)}</section><section className="grid dashboard-grid" style={{ marginTop: 16 }}><div className="card"><h2>Meal discipline</h2>{mealRows.map((meal: any) => <div className="status-line" key={meal.id ?? meal.type ?? meal.mealType}><span><LedgerCell compact status={meal.status ?? "DONE"} label={meal.type ?? meal.mealType} /> {meal.type ?? meal.mealType}</span><span className="muted">{meal.actual ?? meal.notes ?? "Logged"}</span></div>)}</div><div className="card"><h2>Cardio</h2><div className="metric-value">{cardioMinutes} <span className="data">min</span></div><p className="muted">Weekly cardio total</p></div></section></AppShell>;
}
