import Link from "next/link";
import { Activity, BarChart3, CalendarDays, Dumbbell, Home, Settings, UserRound, Weight, Salad } from "lucide-react";

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: Home },
  { href: "/workout/today", label: "Today", icon: Dumbbell },
  { href: "/workout/routine", label: "Routine", icon: Activity },
  { href: "/meals", label: "Meals", icon: Salad },
  { href: "/progress", label: "Progress", icon: Weight },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/calendar", label: "Calendar", icon: CalendarDays },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Primary navigation">
        <Link href="/dashboard" className="brand"><span>Iron</span><strong>Ledger</strong></Link>
        <nav className="nav-list">
          {nav.map((item) => {
            const Icon = item.icon;
            return <Link key={item.href} href={item.href} className="nav-item"><Icon size={18} /><span>{item.label}</span></Link>;
          })}
        </nav>
        <div className="profile-chip"><UserRound size={18} /><span>Sazid</span></div>
      </aside>
      <main className="content">{children}</main>
      <nav className="mobile-tabs" aria-label="Mobile navigation">
        {nav.slice(0, 5).map((item) => {
          const Icon = item.icon;
          return <Link key={item.href} href={item.href} className="mobile-tab"><Icon size={20} /><span>{item.label}</span></Link>;
        })}
      </nav>
    </div>
  );
}
