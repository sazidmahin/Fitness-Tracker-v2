import { AppShell } from "@/components/app-shell";
import { LedgerCell } from "@/components/ledger-cell";
import { getTodayWorkout } from "@/lib/api-client";
import { todayWorkout } from "@/lib/fitness-data";

export default async function TodayWorkoutPage() {
  const workout = await getTodayWorkout();
  const exercises = workout.exerciseLogs ?? [];
  return <AppShell><div className="page-head"><div><p className="eyebrow">{workout.sessionDate ?? todayWorkout.date}</p><h1>{workout.focus ?? todayWorkout.focus}</h1></div><button className="btn btn-primary">Complete workout</button></div><div className="grid">{exercises.map((item: any) => <section className="card" key={item.id ?? item.exerciseName}><div className="status-line" style={{ borderBottom: 0, paddingTop: 0 }}><div className="ledger-row"><LedgerCell status={item.status ?? "PENDING"} label={item.exerciseName ?? item.name} /><div><h3>{item.exerciseName ?? item.name}</h3><p className="muted data">{item.planned ?? item.plannedReps ?? item.actualReps ?? "Log actuals"} / {item.category ?? "PLANNED"}</p></div></div><span className="badge">{item.sourceType ?? item.source ?? "ROUTINE"}</span></div><div className="grid metric-grid" style={{ marginTop: 12 }}><label className="field">Sets<input className="input" placeholder="0" /></label><label className="field">Reps<input className="input" placeholder="10,10,9" /></label><label className="field">Weight kg<input className="input" placeholder="0" /></label><label className="field">Notes<input className="input" placeholder="Form, pain, machine" /></label></div></section>)}</div></AppShell>;
}
