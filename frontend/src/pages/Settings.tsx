import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { useFactories, useLines } from "../api/cameras";
import { useCreateThreshold, useDeleteThreshold, useThresholds } from "../api/thresholds";
import type { Factory, ProductionLine } from "../types";

function ThresholdRow({
  lineId,
  thresholdId,
  defectType,
  maxPerHour,
  confidenceThreshold,
  enabled,
}: {
  lineId: string;
  thresholdId: string;
  defectType: string | null;
  maxPerHour: number;
  confidenceThreshold: number;
  enabled: boolean;
}) {
  const del = useDeleteThreshold(lineId);
  return (
    <tr className="border-t border-notion-border text-sm">
      <td className="py-2 pr-4 text-notion-text">{defectType ?? <span className="italic text-notion-text-secondary">all types</span>}</td>
      <td className="py-2 pr-4 font-mono text-notion-text">{maxPerHour}</td>
      <td className="py-2 pr-4 font-mono text-notion-text">{(confidenceThreshold * 100).toFixed(0)}%</td>
      <td className="py-2 pr-4">
        <span className={`text-xs px-1.5 py-0.5 rounded ${enabled ? "bg-green-50 text-status-online" : "bg-notion-hover text-notion-text-secondary"}`}>
          {enabled ? "on" : "off"}
        </span>
      </td>
      <td className="py-2">
        <button
          onClick={() => del.mutate(thresholdId)}
          className="p-1 rounded hover:bg-notion-hover text-notion-text-secondary hover:text-status-offline"
        >
          <Trash2 size={13} />
        </button>
      </td>
    </tr>
  );
}

function LineThresholds({ line }: { line: ProductionLine }) {
  const { data: thresholds } = useThresholds(line.id);
  const create = useCreateThreshold(line.id);
  const [form, setForm] = useState({ defect_type: "", max_defects_per_hour: 10, yolo_confidence_threshold: 0.5 });

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    create.mutate({
      defect_type: form.defect_type || undefined,
      max_defects_per_hour: form.max_defects_per_hour,
      yolo_confidence_threshold: form.yolo_confidence_threshold,
      enabled: true,
    });
    setForm({ defect_type: "", max_defects_per_hour: 10, yolo_confidence_threshold: 0.5 });
  };

  return (
    <div className="mt-4 panel p-4">
      <p className="text-sm font-medium text-notion-text mb-3">{line.name}</p>

      {thresholds && thresholds.length > 0 ? (
        <table className="w-full text-left mb-4">
          <thead>
            <tr className="text-xs text-notion-text-secondary uppercase tracking-wide">
              <th className="pb-1 pr-4 font-medium">Defect type</th>
              <th className="pb-1 pr-4 font-medium">Max/hr</th>
              <th className="pb-1 pr-4 font-medium">YOLO threshold</th>
              <th className="pb-1 pr-4 font-medium">Status</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {thresholds.map((t) => (
              <ThresholdRow
                key={t.id}
                lineId={line.id}
                thresholdId={t.id}
                defectType={t.defect_type}
                maxPerHour={t.max_defects_per_hour}
                confidenceThreshold={t.yolo_confidence_threshold}
                enabled={t.enabled}
              />
            ))}
          </tbody>
        </table>
      ) : (
        <p className="text-sm text-notion-text-secondary mb-3">No thresholds configured.</p>
      )}

      <form onSubmit={submit} className="flex items-end gap-2 flex-wrap">
        <div className="flex flex-col gap-1">
          <label className="text-xs text-notion-text-secondary">Defect type (blank = all)</label>
          <input
            className="border border-notion-border rounded px-2 py-1 text-sm w-36 focus:outline-none focus:ring-1 focus:ring-notion-text"
            placeholder="e.g. hole"
            value={form.defect_type}
            onChange={(e) => setForm((f) => ({ ...f, defect_type: e.target.value }))}
          />
        </div>
        <div className="flex flex-col gap-1">
          <label className="text-xs text-notion-text-secondary">Max defects/hr</label>
          <input
            type="number"
            min={1}
            className="border border-notion-border rounded px-2 py-1 text-sm w-20 font-mono focus:outline-none focus:ring-1 focus:ring-notion-text"
            value={form.max_defects_per_hour}
            onChange={(e) => setForm((f) => ({ ...f, max_defects_per_hour: Number(e.target.value) }))}
          />
        </div>
        <div className="flex flex-col gap-1">
          <label className="text-xs text-notion-text-secondary">YOLO confidence min</label>
          <input
            type="number"
            min={0}
            max={1}
            step={0.05}
            className="border border-notion-border rounded px-2 py-1 text-sm w-20 font-mono focus:outline-none focus:ring-1 focus:ring-notion-text"
            value={form.yolo_confidence_threshold}
            onChange={(e) => setForm((f) => ({ ...f, yolo_confidence_threshold: Number(e.target.value) }))}
          />
        </div>
        <button type="submit" className="btn-primary flex items-center gap-1.5">
          <Plus size={13} />
          Add
        </button>
      </form>
    </div>
  );
}

function FactorySection({ factory }: { factory: Factory }) {
  const { data: lines } = useLines(factory.id);

  return (
    <div className="mb-8">
      <h2 className="text-sm font-semibold text-notion-text mb-1">{factory.name}</h2>
      <p className="text-xs text-notion-text-secondary mb-3">{factory.location ?? "No location"} · {factory.timezone}</p>
      {lines?.map((line) => <LineThresholds key={line.id} line={line} />)}
    </div>
  );
}

export default function Settings() {
  const { data: factories, isLoading } = useFactories();

  return (
    <>
      <div className="mb-6">
        <h1 className="text-base font-semibold text-notion-text">Settings</h1>
        <p className="text-xs text-notion-text-secondary mt-0.5">
          Configure quality thresholds per production line.
        </p>
      </div>

      {isLoading && <p className="text-sm text-notion-text-secondary">Loading…</p>}

      {factories?.map((f) => <FactorySection key={f.id} factory={f} />)}

      {factories?.length === 0 && (
        <p className="text-sm text-notion-text-secondary">No factories configured yet.</p>
      )}
    </>
  );
}
