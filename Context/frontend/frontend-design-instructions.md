# Frontend Design Instructions — Personal Fitness OS (Sazid)

Give this file directly to Codex (or any coding agent) alongside the technical requirements doc. It defines the visual identity and implementation rules for the Next.js + TypeScript + Tailwind CSS frontend. Follow it exactly — don't substitute a generic dashboard template.

## 1. Concept

**"Iron Ledger."** This is not a wellness app — it's a personal training log for someone doing serious body recomposition (147kg → 105kg and counting), tracking sets/reps/weights/cardio/meals every day. The UI should feel like a disciplined logbook crossed with gym equipment: dark, precise, high-contrast, numbers-first. No pastel wellness gradients, no rounded bubbly cheerfulness, no stock-icon dashboard look.

The **signature element** is the "Ledger Grid" — a small-square, color-coded status grid (like a punch-card / contribution-graph) used consistently for the weekly routine, the /calendar view, and the workout checklist. Every day/exercise is a stamped square whose color is its status (done, skipped, partial, pending, replaced). This single visual motif repeats everywhere so the whole app reads as one system, and it directly encodes real data (BR-003 statuses) instead of being decorative.

Dark mode only for MVP — this is a single-user personal tool used early morning and post-gym in low light. Don't build a light theme unless asked.

## 2. Color Palette

Use these exact hex values. Define them as CSS variables / Tailwind theme tokens, never hardcode hex in components.

### Base (graphite, not pure black)
| Token | Hex | Use |
|---|---|---|
| `--bg-canvas` | `#12151A` | App background |
| `--bg-surface` | `#1B1F26` | Cards, panels |
| `--bg-surface-raised` | `#232830` | Modals, dropdowns, popovers |
| `--border-hairline` | `#2C323C` | Default borders/dividers |
| `--border-strong` | `#3A414D` | Inputs, focus containers |
| `--text-primary` | `#F4F5F7` | Headings, primary content |
| `--text-secondary` | `#9AA3B2` | Labels, secondary text |
| `--text-muted` | `#626A78` | Placeholders, timestamps, disabled |

### Accent — "Iron & Copper"
| Token | Hex | Use |
|---|---|---|
| `--accent-copper` | `#C2793A` | Primary CTA, active nav item, progress rings, key data highlights |
| `--accent-copper-hover` | `#D8894A` | Hover/pressed state of primary accent |
| `--accent-steel` | `#4FA3D1` | Links, secondary actions, chart line #2, info states |

Do not use warm terracotta near `#D97757` — too close to Claude's own UI accent, avoid it. Copper here is more amber/brown, not pink-clay.

### Semantic status colors (drives the Ledger Grid everywhere: workout checklist, calendar, dashboard)
| Status | Token | Hex |
|---|---|---|
| DONE | `--status-done` | `#52C97A` |
| PARTIAL | `--status-partial` | `#E0B23D` |
| SKIPPED | `--status-skipped` | `#E2574C` |
| PENDING | `--status-pending` | `#3A414D` |
| REPLACED | `--status-replaced` | `#8B7FD6` |

These five colors must be used consistently — never repurpose `status-done` green for anything except a DONE state, etc. This consistency is what makes the ledger grid legible at a glance.

### Intensity levels (routine days, cardio)
| Level | Hex |
|---|---|
| LOW | `#4FA3D1` |
| MODERATE | `#C2793A` |
| HIGH | `#E2574C` |

### Chart palette (weight, waist, cardio, analytics — in order of series)
`#C2793A` → `#4FA3D1` → `#52C97A` → `#E0B23D` → `#8B7FD6`

### Feedback colors (toasts, form validation)
- Error: `#E2574C` on `#2A1917` background
- Success: `#52C97A` on `#16241C` background
- Warning: `#E0B23D` on `#28220F` background

## 3. Typography

Three-face system — pick fonts with a technical, precise character, not soft/friendly ones.

- **Display / headings:** `Space Grotesk` (600–700 weight). Used for page titles, section headers, big dashboard numbers (e.g. current weight).
- **Body / UI:** `Inter` (400–500 weight). Used for all body copy, nav, buttons, form labels.
- **Data / numeric:** `JetBrains Mono` (400–500 weight), with `font-variant-numeric: tabular-nums`. Used for **every number that represents a logged value**: weights (kg), reps, sets, durations, dates, waist measurements, API-style IDs. This is what makes the app feel like a precise instrument rather than a lifestyle app — numbers should visually stand apart from prose.

### Type scale (rem, 16px base)
| Role | Size | Weight | Face |
|---|---|---|---|
| Display (dashboard hero number, e.g. "105.2 kg") | 3rem / 48px | 700 | Space Grotesk |
| H1 (page title) | 1.75rem / 28px | 600 | Space Grotesk |
| H2 (section header) | 1.25rem / 20px | 600 | Space Grotesk |
| H3 (card title) | 1rem / 16px | 600 | Space Grotesk |
| Body | 0.9375rem / 15px | 400 | Inter |
| Small / caption | 0.8125rem / 13px | 400 | Inter |
| Data value (inline, e.g. "4×8-12") | 0.9375rem / 15px | 500 | JetBrains Mono |
| Data value (large, e.g. weight readout) | 1.5–3rem | 600–700 | JetBrains Mono |

## 4. Layout & Spacing

- Base spacing unit: 4px. Use multiples of 4 for all padding/margin/gap (4, 8, 12, 16, 24, 32, 48, 64).
- Border radius: keep it modest and consistent — `6px` for inputs/chips/badges, `10px` for cards, `12px` for modals. Avoid fully-rounded pill buttons except for status chips/badges (those can be `9999px`, matching the "stamp" metaphor). Avoid zero-radius — this isn't a broadsheet/newspaper layout.
- Max content width: `1280px` centered, with `24px` gutters on desktop, `16px` on mobile.
- Cards: `1px solid var(--border-hairline)` on `--bg-surface`, no heavy drop shadows — use a very subtle shadow (`0 1px 2px rgba(0,0,0,0.4)`) or none at all. Depth comes from the surface-color steps (canvas → surface → raised), not shadows.
- Grid: 12-column responsive grid. Dashboard cards use a 2–3 column layout on desktop, single column stacked on mobile.

## 5. The Ledger Grid (signature component)

Build one reusable component, e.g. `<LedgerCell status="DONE" label="Hack Squat" />`, used in three places:

1. **`/workout/today`** — one cell per planned exercise, tappable to cycle Done/Skip/Partial or open a detail sheet.
2. **`/calendar`** — one cell per day of the month, colored by that day's dominant status (workout completion + meal logging + cardio combined — pick the worst status of the day if mixed, so problems are visible).
3. **`/dashboard`** — a 7-cell mini strip showing the current week at a glance.

Cell spec: `28×28px` (desktop) / `24×24px` (mobile), `6px` radius, filled with the status color at full opacity, `2px` gap between cells, subtle `1px` inset border in `--border-hairline` for definition against the fill color. On hover/focus, scale to `1.08` with a `120ms ease-out` transition and show a tooltip with exercise/day detail.

## 6. Components

- **Buttons:** Primary = solid `--accent-copper` fill, `--bg-canvas`-dark text for contrast, `8px` radius, `500` weight Inter. Secondary = outline `--border-strong`, transparent fill. Destructive = outline `--status-skipped`. No gradients on buttons.
- **Inputs:** `--bg-surface` fill, `1px solid --border-strong`, `6px` radius, focus ring = `2px solid --accent-steel` with `2px` offset (visible keyboard focus is required everywhere).
- **Nav (sidebar on desktop, bottom tab bar on mobile):** icons + labels for the 10 routes (Dashboard, Today's Workout, Routine, Meals, Progress, Analytics, Calendar, Settings). Active item gets a `2px` copper left-border (sidebar) or copper icon fill (mobile tab).
- **Charts (Recharts/Tremor):** thin `1.5px` lines, no fill/area gradients by default, dots only on hover, gridlines in `--border-hairline` at low opacity, tooltips styled as `--bg-surface-raised` cards.
- **Tables (exercise history, food presets):** zebra-free, hairline row dividers only, numeric columns right-aligned in JetBrains Mono with tabular-nums.
- **Empty states:** direct and instructional in the interface's voice — e.g. "No workout logged for today. Start today's session." with a single primary action, not generic illustrations.
- **Badges (source_type, skip_reason, meal_type):** small pill shape, `9999px` radius, `11px` uppercase Inter 600, colored by category using a muted/desaturated variant of the relevant palette color at ~20% background opacity + full-opacity text.

## 7. Motion

Keep it minimal and functional — this is a tool, not a marketing site.
- Status changes (marking exercise Done/Skip): `150ms` color transition + a brief scale pulse on the ledger cell.
- Page/route transitions: none or a simple `100ms` fade — no slide-in panels.
- Respect `prefers-reduced-motion`: disable scale/pulse effects, keep only opacity fades.

## 8. Accessibility & Responsiveness

- All color pairings above meet WCAG AA contrast on their intended background (verify `text-secondary` and `text-muted` against `bg-surface` specifically when used on cards).
- Never convey status by color alone in the Ledger Grid — pair with a shape/icon or accessible label (`aria-label="Hack Squat: Done"`) since color-blind users need to distinguish DONE/green from SKIPPED/red.
- Mobile-first: build `/workout/today`, `/dashboard`, and `/meals` for a 375px viewport first, since logging happens mid-workout on a phone. Sidebar collapses to a bottom tab bar under `768px`.
- Minimum tap target `44×44px` on mobile for all interactive elements, including ledger cells (use invisible padding around the 24px visual cell).

## 9. Tailwind config starting point

Drop this into `tailwind.config.ts` under `theme.extend`:

```ts
extend: {
  colors: {
    canvas: "#12151A",
    surface: "#1B1F26",
    "surface-raised": "#232830",
    border: { hairline: "#2C323C", strong: "#3A414D" },
    text: { primary: "#F4F5F7", secondary: "#9AA3B2", muted: "#626A78" },
    accent: { copper: "#C2793A", "copper-hover": "#D8894A", steel: "#4FA3D1" },
    status: {
      done: "#52C97A",
      partial: "#E0B23D",
      skipped: "#E2574C",
      pending: "#3A414D",
      replaced: "#8B7FD6",
    },
    intensity: { low: "#4FA3D1", moderate: "#C2793A", high: "#E2574C" },
  },
  fontFamily: {
    display: ["Space Grotesk", "sans-serif"],
    body: ["Inter", "sans-serif"],
    mono: ["JetBrains Mono", "monospace"],
  },
  borderRadius: {
    sm: "6px",
    md: "10px",
    lg: "12px",
  },
}
```

Load fonts via `next/font/google` for `Space_Grotesk`, `Inter`, and `JetBrains_Mono` rather than a CDN link, to keep load fast and avoid layout shift.

## 10. Page-specific direction (from Section 14 of the spec)

- **/login, /onboarding:** minimal, centered single-column form on `--bg-canvas`, no marketing copy — this is a private tool, not a landing page.
- **/dashboard:** hero = today's weight in the large mono display style + 7-day trend arrow (copper up-bad / green down-good, since the goal is fat loss), ledger-grid week strip, then stacked cards for meals/workout/cardio status.
- **/workout/today:** ledger grid list, each row expandable to log actual sets/reps/weight in mono-styled inputs.
- **/workout/routine:** table/list editor per weekday, `source_type` shown as a small badge (Original/Added/Modified) using neutral colors (don't reuse status colors here — they mean something different).
- **/analytics:** chart-forward, one metric per card, use the chart palette in section 2 consistently across weight/waist/cardio graphs.
- **/calendar:** full-month ledger grid, tap a day to see that day's detail in a side sheet/modal.

---

Follow this document over any default component-library styling. If a library component (shadcn/ui, Tremor, etc.) ships its own colors, override them with these tokens rather than using the library defaults.
