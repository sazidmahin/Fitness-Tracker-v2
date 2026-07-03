import { AppShell } from "@/components/app-shell";
import { metrics } from "@/lib/fitness-data";

export default function ProgressPage() {
  return <AppShell><div className="page-head"><div><p className="eyebrow">Body metrics</p><h1>Progress</h1></div><button className="btn btn-primary">Add metric</button></div><section className="grid metric-grid">{metrics.slice(0,2).map(metric => <div className="card" key={metric.label}><p className="muted">{metric.label}</p><div><span className="metric-value">{metric.value}</span> <span className="data">{metric.unit}</span></div><p className="data muted">{metric.delta}</p></div>)}</section><section className="card" style={{ marginTop: 16 }}><h2>Progress photos</h2><p className="muted">No photos uploaded yet.</p><button className="btn">Add photo metadata</button></section></AppShell>;
}
