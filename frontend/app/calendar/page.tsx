import { AppShell } from "@/components/app-shell";
import { LedgerCell } from "@/components/ledger-cell";
import { calendarDays } from "@/lib/fitness-data";

export default function CalendarPage() {
  return <AppShell><div className="page-head"><div><p className="eyebrow">Monthly ledger</p><h1>July 2026</h1></div><button className="btn">Today</button></div><section className="calendar-grid">{calendarDays.map(day => <div className="calendar-day" key={day.day}><span className="data">{day.day}</span><LedgerCell compact status={day.status} label={`July ${day.day}`} /></div>)}</section></AppShell>;
}
