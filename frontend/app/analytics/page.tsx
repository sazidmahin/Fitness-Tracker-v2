import { AppShell } from "@/components/app-shell";

export default function AnalyticsPage() {
  const bars = [80, 76, 72, 68, 64, 58, 52, 48];
  return <AppShell><div className="page-head"><div><p className="eyebrow">Trends</p><h1>Analytics</h1></div><button className="btn">Export</button></div><section className="grid dashboard-grid"><div className="card"><h2>Weight trend</h2><div className="chart-bars">{bars.map((height, index) => <span key={index} style={{ height: `${height}%` }} />)}</div><p className="muted data">7-day average: 104.4 kg</p></div><div className="card"><h2>Completion</h2><div className="metric-value">72%</div><p className="muted">DONE + PARTIAL weighted completion across planned exercises.</p></div></section><section className="grid metric-grid" style={{ marginTop: 16 }}><div className="card"><h3>Cardio</h3><p className="metric-value">40 min</p></div><div className="card"><h3>Meals</h3><p className="metric-value">2 days</p></div><div className="card"><h3>Skipped</h3><p className="metric-value">1</p></div><div className="card"><h3>Waist</h3><p className="metric-value">-0.5 in</p></div></section></AppShell>;
}
