import { useEffect, useRef } from "react";
import { AlertTriangle, Check, X } from "lucide-react";
import { useAcknowledgeAlert, useAlerts } from "../../api/alerts";
import { formatDistanceToNow } from "../utils/time";

export default function AlertTray({ onClose }: { onClose: () => void }) {
  const { data: alerts } = useAlerts(false);
  const acknowledge = useAcknowledgeAlert();
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) onClose();
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, [onClose]);

  return (
    <div
      ref={ref}
      className="absolute right-0 top-10 w-80 bg-white border border-notion-border rounded shadow-lg z-50"
    >
      <div className="flex items-center justify-between px-4 py-3 border-b border-notion-border">
        <span className="text-sm font-medium">Alerts</span>
        <button onClick={onClose} className="p-1 rounded hover:bg-notion-hover">
          <X size={14} className="text-notion-text-secondary" />
        </button>
      </div>

      <div className="max-h-80 overflow-y-auto">
        {!alerts || alerts.length === 0 ? (
          <div className="px-4 py-6 text-center text-sm text-notion-text-secondary">
            No unacknowledged alerts
          </div>
        ) : (
          alerts.map((alert) => (
            <div
              key={alert.id}
              className="flex items-start gap-3 px-4 py-3 border-b border-notion-border last:border-0 hover:bg-notion-bg-secondary"
            >
              <AlertTriangle
                size={14}
                className={`mt-0.5 shrink-0 ${
                  alert.severity === "critical" ? "text-status-offline" : "text-status-warning"
                }`}
              />
              <div className="flex-1 min-w-0">
                <p className="text-sm text-notion-text leading-snug">{alert.message}</p>
                <p className="text-xs text-notion-text-secondary mt-0.5">
                  {formatDistanceToNow(alert.created_at)}
                </p>
              </div>
              <button
                onClick={() => acknowledge.mutate(alert.id)}
                className="shrink-0 p-1 rounded hover:bg-notion-hover"
                title="Acknowledge"
              >
                <Check size={13} className="text-status-online" />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
