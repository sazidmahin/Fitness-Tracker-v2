import type { Status } from "@/lib/fitness-data";

const statusClass: Record<Status, string> = {
  DONE: "ledger-done",
  PARTIAL: "ledger-partial",
  SKIPPED: "ledger-skipped",
  PENDING: "ledger-pending",
  REPLACED: "ledger-replaced",
};

export function LedgerCell({ status, label, compact = false }: { status: Status; label: string; compact?: boolean }) {
  return <span className={`ledger-cell ${statusClass[status]} ${compact ? "ledger-cell-compact" : ""}`} aria-label={`${label}: ${status}`} title={`${label}: ${status}`} />;
}
