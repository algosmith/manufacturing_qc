import { Bell } from "lucide-react";
import { useState } from "react";
import { useDashboardSummary } from "../../api/dashboard";
import AlertTray from "../alerts/AlertTray";

export default function TopBar() {
  const { data: summary } = useDashboardSummary();
  const [alertsOpen, setAlertsOpen] = useState(false);

  return (
    <header className="h-12 shrink-0 border-b border-notion-border bg-notion-bg flex items-center px-6 gap-4">
      <div className="flex items-center gap-3 flex-1">
        <StatChip label="Online" value={summary?.cameras_online ?? "—"} color="text-status-online" />
        <StatChip label="Offline" value={summary?.cameras_offline ?? "—"} color="text-status-offline" />
        <StatChip
          label="Defects/hr"
          value={summary?.defects_last_hour ?? "—"}
          color={summary && summary.defects_last_hour > 0 ? "text-status-warning" : "text-notion-text"}
        />
        <StatChip
          label="Avg Quality"
          value={summary?.avg_quality_score != null ? `${summary.avg_quality_score}%` : "—"}
          color="text-notion-text"
          mono
        />
      </div>

      <div className="relative">
        <button
          onClick={() => setAlertsOpen((o) => !o)}
          className="relative p-2 rounded hover:bg-notion-hover transition-colors"
        >
          <Bell size={16} className="text-notion-text-secondary" />
          {summary && summary.unacknowledged_alerts > 0 && (
            <span className="absolute -top-0.5 -right-0.5 bg-status-offline text-white text-[10px] font-semibold rounded-full w-4 h-4 flex items-center justify-center">
              {summary.unacknowledged_alerts > 9 ? "9+" : summary.unacknowledged_alerts}
            </span>
          )}
        </button>
        {alertsOpen && <AlertTray onClose={() => setAlertsOpen(false)} />}
      </div>
    </header>
  );
}

function StatChip({
  label,
  value,
  color,
  mono,
}: {
  label: string;
  value: string | number;
  color: string;
  mono?: boolean;
}) {
  return (
    <div className="stat-chip">
      <span className="text-notion-text-secondary">{label}</span>
      <span className={`${color} font-medium ${mono ? "font-mono" : ""}`}>{value}</span>
    </div>
  );
}
