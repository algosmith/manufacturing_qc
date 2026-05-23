import { AlertTriangle, Clock } from "lucide-react";
import type { CameraLiveSummary } from "../../types";
import LiveFeed from "./LiveFeed";
import { formatDistanceToNow } from "../utils/time";

const STATUS_DOT: Record<string, string> = {
  online: "bg-status-online",
  offline: "bg-status-offline",
  unknown: "bg-status-unknown",
};

interface Props {
  summary: CameraLiveSummary;
  onClick: () => void;
}

export default function CameraCard({ summary, onClick }: Props) {
  const hasDefects = summary.defects_last_hour > 0;

  return (
    <button
      onClick={onClick}
      className="panel text-left hover:shadow-sm transition-shadow overflow-hidden w-full"
    >
      {/* Video / placeholder */}
      <div className="relative h-36 bg-notion-bg-secondary overflow-hidden">
        <LiveFeed streamUrl={summary.stream_url} className="h-36" />
        {/* Status dot */}
        <span className="absolute top-2 left-2 flex items-center gap-1.5 bg-white/80 rounded px-1.5 py-0.5 text-xs">
          <span className={`inline-block w-1.5 h-1.5 rounded-full ${STATUS_DOT[summary.status] ?? STATUS_DOT.unknown}`} />
          {summary.status}
        </span>
        {/* Defect badge */}
        {hasDefects && (
          <span className="absolute top-2 right-2 flex items-center gap-1 bg-status-offline text-white rounded px-1.5 py-0.5 text-xs">
            <AlertTriangle size={10} />
            {summary.defects_last_hour}
          </span>
        )}
      </div>

      {/* Info */}
      <div className="px-3 py-2.5 space-y-1">
        <p className="text-sm font-medium text-notion-text truncate">{summary.camera_name}</p>

        <div className="flex items-center justify-between">
          <span className="text-xs text-notion-text-secondary">Quality</span>
          <span className="font-mono text-xs font-medium text-notion-text">
            {summary.avg_quality_score != null ? `${summary.avg_quality_score.toFixed(1)}%` : "—"}
          </span>
        </div>

        {summary.last_inspection_at && (
          <div className="flex items-center gap-1 text-xs text-notion-text-secondary">
            <Clock size={10} />
            {formatDistanceToNow(summary.last_inspection_at)}
          </div>
        )}
      </div>
    </button>
  );
}
