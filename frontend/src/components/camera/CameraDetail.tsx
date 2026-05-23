import { useEffect, useRef } from "react";
import { X, CheckCircle, XCircle, Clock } from "lucide-react";
import { useInspections } from "../../api/inspections";
import type { CameraLiveSummary, Inspection } from "../../types";
import LiveFeed from "./LiveFeed";
import DefectOverlay from "../defects/DefectOverlay";
import DefectChart from "../defects/DefectChart";
import { formatDistanceToNow, formatTime } from "../utils/time";

interface Props {
  summary: CameraLiveSummary;
  onClose: () => void;
}

function InspectionRow({ insp }: { insp: Inspection }) {
  const confirmed = insp.defects.filter((d) => d.vlm_confirmed !== false);

  return (
    <div className="border border-notion-border rounded p-3 space-y-2">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1.5 text-xs text-notion-text-secondary">
          <Clock size={11} />
          {formatTime(insp.captured_at)} · {formatDistanceToNow(insp.captured_at)}
        </div>
        <div className="flex items-center gap-2">
          {insp.quality_score != null && (
            <span className="font-mono text-xs font-medium">{insp.quality_score.toFixed(1)}%</span>
          )}
          {insp.passed != null &&
            (insp.passed ? (
              <CheckCircle size={13} className="text-status-online" />
            ) : (
              <XCircle size={13} className="text-status-offline" />
            ))}
          <span
            className={`text-xs px-1.5 py-0.5 rounded ${
              insp.stage === "vlm_complete" ? "bg-notion-hover" : "bg-status-warning/10 text-status-warning"
            }`}
          >
            {insp.stage}
          </span>
        </div>
      </div>

      {/* Frame with defect overlays */}
      {insp.frame_s3_key && (
        <div className="relative h-32 bg-notion-bg-secondary rounded overflow-hidden">
          <img
            src={`/frames/${insp.frame_s3_key}`}
            alt="Inspection frame"
            className="w-full h-full object-cover"
            onError={(e) => ((e.target as HTMLImageElement).style.display = "none")}
          />
          <DefectOverlay defects={insp.defects} width={320} height={128} />
        </div>
      )}

      {/* Defect list */}
      {confirmed.length > 0 && (
        <div className="space-y-1">
          {confirmed.map((d) => (
            <div key={d.id} className="flex items-start gap-2 text-xs">
              <span
                className={`shrink-0 px-1.5 py-0.5 rounded text-white text-[10px] ${
                  d.vlm_severity === "critical"
                    ? "bg-status-offline"
                    : d.vlm_severity === "major"
                    ? "bg-status-warning"
                    : "bg-blue-400"
                }`}
              >
                {d.vlm_severity ?? "?"}
              </span>
              <span className="text-notion-text">{d.defect_type}</span>
              {d.vlm_description && (
                <span className="text-notion-text-secondary truncate">{d.vlm_description}</span>
              )}
              <span className="ml-auto font-mono text-notion-text-secondary shrink-0">
                {(d.yolo_confidence * 100).toFixed(0)}%
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function CameraDetail({ summary, onClose }: Props) {
  const { data: inspections } = useInspections(summary.camera_id, 20);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [onClose]);

  return (
    <div className="fixed inset-0 z-40 flex">
      {/* Backdrop */}
      <div className="flex-1 bg-black/20" onClick={onClose} />

      {/* Panel */}
      <div ref={ref} className="w-[420px] bg-white border-l border-notion-border flex flex-col h-full shadow-xl">
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-notion-border shrink-0">
          <div>
            <p className="text-sm font-medium text-notion-text">{summary.camera_name}</p>
            <p className="text-xs text-notion-text-secondary capitalize">{summary.status}</p>
          </div>
          <button onClick={onClose} className="p-1.5 rounded hover:bg-notion-hover">
            <X size={15} className="text-notion-text-secondary" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto">
          {/* Live feed */}
          <div className="h-48 border-b border-notion-border">
            <LiveFeed streamUrl={summary.stream_url} className="h-48" />
          </div>

          <div className="p-4 space-y-4">
            {/* Defect rate chart */}
            <div>
              <p className="text-xs font-medium text-notion-text-secondary uppercase tracking-wider mb-2">
                Defect rate (last 50 frames)
              </p>
              <DefectChart cameraId={summary.camera_id} />
            </div>

            {/* Inspection history */}
            <div>
              <p className="text-xs font-medium text-notion-text-secondary uppercase tracking-wider mb-2">
                Inspection history
              </p>
              <div className="space-y-3">
                {!inspections || inspections.length === 0 ? (
                  <p className="text-sm text-notion-text-secondary text-center py-4">No flagged frames yet</p>
                ) : (
                  inspections.map((insp) => <InspectionRow key={insp.id} insp={insp} />)
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
