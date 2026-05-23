import { useCameraLiveSummaries } from "../../api/dashboard";
import CameraCard from "./CameraCard";
import type { CameraLiveSummary } from "../../types";

interface Props {
  lineFilter: string | null;
  onSelectCamera: (summary: CameraLiveSummary) => void;
}

export default function CameraGrid({ lineFilter, onSelectCamera }: Props) {
  const { data: summaries, isLoading, isError } = useCameraLiveSummaries();

  if (isLoading) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="panel h-52 animate-pulse bg-notion-hover" />
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex items-center justify-center h-40 text-sm text-notion-text-secondary">
        Failed to load cameras — is the API running?
      </div>
    );
  }

  if (!summaries || summaries.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-60 text-sm text-notion-text-secondary gap-2">
        <span>No cameras configured.</span>
        <span className="text-xs">Create a factory → production line → camera via the API or Settings.</span>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
      {summaries.map((s) => (
        <CameraCard key={s.camera_id} summary={s} onClick={() => onSelectCamera(s)} />
      ))}
    </div>
  );
}
