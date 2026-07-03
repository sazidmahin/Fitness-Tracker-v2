import { AppShell } from "@/components/app-shell";
import { routineDays } from "@/lib/fitness-data";

export default function RoutinePage() {
  return <AppShell><div className="page-head"><div><p className="eyebrow">Seed routine</p><h1>Sazid Fat-Loss + Muscle-Gain Routine v1</h1></div><button className="btn">Add exercise</button></div><div className="card"><table className="table"><thead><tr><th>Day</th><th>Focus</th><th>Intensity</th><th>Exercises</th></tr></thead><tbody>{routineDays.map(day => <tr key={day.weekday}><td className="data">{day.weekday}</td><td>{day.focus}</td><td><span className="badge">{day.intensity}</span></td><td className="data">{day.count}</td></tr>)}</tbody></table></div></AppShell>;
}
