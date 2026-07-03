import { AppShell } from "@/components/app-shell";
import { LedgerCell } from "@/components/ledger-cell";
import { meals } from "@/lib/fitness-data";

export default function MealsPage() {
  return <AppShell><div className="page-head"><div><p className="eyebrow">Meal logs</p><h1>Meals</h1></div><button className="btn btn-primary">Log meal</button></div><div className="grid">{meals.map(meal => <section className="card" key={meal.type}><div className="status-line" style={{ borderBottom: 0 }}><div className="ledger-row"><LedgerCell status={meal.status} label={meal.type} /><div><h3>{meal.type}</h3><p className="muted">Plan: {meal.plan}</p></div></div><span className="data">{meal.actual}</span></div></section>)}</div></AppShell>;
}
