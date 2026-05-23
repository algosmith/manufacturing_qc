import type { Defect } from "../../types";

const SEVERITY_COLORS: Record<string, string> = {
  critical: "#E74C3C",
  major: "#F39C12",
  minor: "#3498DB",
};

interface Props {
  defects: Defect[];
  width: number;
  height: number;
}

export default function DefectOverlay({ defects, width, height }: Props) {
  const confirmed = defects.filter((d) => d.vlm_confirmed !== false);

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="absolute inset-0 w-full h-full pointer-events-none"
    >
      {confirmed.map((d) => {
        if (d.bbox_x == null || d.bbox_y == null || d.bbox_w == null || d.bbox_h == null) return null;
        const x = d.bbox_x * width;
        const y = d.bbox_y * height;
        const w = d.bbox_w * width;
        const h = d.bbox_h * height;
        const color = SEVERITY_COLORS[d.vlm_severity ?? "minor"] ?? "#3498DB";

        return (
          <g key={d.id}>
            <rect x={x} y={y} width={w} height={h} fill="none" stroke={color} strokeWidth={1.5} />
            <rect x={x} y={y - 14} width={Math.max(w, 60)} height={13} fill={color} opacity={0.85} rx={2} />
            <text x={x + 3} y={y - 3} fontSize={9} fill="white">
              {d.defect_type} {d.vlm_severity ? `· ${d.vlm_severity}` : ""}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
