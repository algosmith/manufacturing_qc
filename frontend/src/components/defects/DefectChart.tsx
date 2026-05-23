import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { useInspections } from "../../api/inspections";
import { formatTime } from "../utils/time";

interface Props {
  cameraId: string;
}

export default function DefectChart({ cameraId }: Props) {
  const { data: inspections } = useInspections(cameraId, 50);

  const chartData = (inspections ?? [])
    .slice()
    .reverse()
    .map((insp) => ({
      time: formatTime(insp.captured_at),
      defects: insp.defect_count,
      quality: insp.quality_score ?? 0,
    }));

  if (chartData.length === 0) {
    return (
      <div className="flex items-center justify-center h-28 text-sm text-notion-text-secondary">
        No inspection data yet
      </div>
    );
  }

  return (
    <div className="h-28">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData} margin={{ top: 4, right: 8, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#E3E2E0" />
          <XAxis dataKey="time" tick={{ fontSize: 9, fill: "#787774" }} interval="preserveStartEnd" />
          <YAxis tick={{ fontSize: 9, fill: "#787774" }} />
          <Tooltip
            contentStyle={{ fontSize: 11, border: "1px solid #E3E2E0", borderRadius: 4 }}
            labelStyle={{ color: "#37352F" }}
          />
          <Line
            type="monotone"
            dataKey="defects"
            stroke="#E74C3C"
            strokeWidth={1.5}
            dot={false}
            name="Defects"
          />
          <Line
            type="monotone"
            dataKey="quality"
            stroke="#2ECC71"
            strokeWidth={1.5}
            dot={false}
            name="Quality %"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
