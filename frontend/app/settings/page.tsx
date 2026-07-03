import { AppShell } from "@/components/app-shell";

export default function SettingsPage() {
  return <AppShell><div className="page-head"><div><p className="eyebrow">Preferences</p><h1>Settings</h1></div></div><section className="card"><div className="grid metric-grid"><label className="field">Weight unit<select className="input"><option>KG</option></select></label><label className="field">Length unit<select className="input"><option>IN</option></select></label><label className="field">Timezone<input className="input" defaultValue="Asia/Dhaka" /></label><label className="field">Weekly cardio target<input className="input" defaultValue="150" /></label></div></section></AppShell>;
}
