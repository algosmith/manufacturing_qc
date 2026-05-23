import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import CameraGrid from "../components/camera/CameraGrid";
import CameraDetail from "../components/camera/CameraDetail";
import type { CameraLiveSummary } from "../types";

export default function Dashboard() {
  const [searchParams] = useSearchParams();
  const lineFilter = searchParams.get("line");
  const [selected, setSelected] = useState<CameraLiveSummary | null>(null);

  return (
    <>
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h1 className="text-base font-semibold text-notion-text">Camera Dashboard</h1>
          {lineFilter && (
            <p className="text-xs text-notion-text-secondary mt-0.5">Filtered by line</p>
          )}
        </div>
      </div>

      <CameraGrid lineFilter={lineFilter} onSelectCamera={setSelected} />

      {selected && (
        <CameraDetail summary={selected} onClose={() => setSelected(null)} />
      )}
    </>
  );
}
