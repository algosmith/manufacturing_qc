export type CameraStatus = "online" | "offline" | "unknown";
export type InspectionStage = "vlm_pending" | "vlm_complete" | "yolo_clear";
export type AlertSeverity = "warning" | "critical";
export type AlertType = "defect_threshold" | "camera_offline";
export type DefectSeverity = "minor" | "major" | "critical";

export interface Factory {
  id: string;
  name: string;
  location: string | null;
  timezone: string;
  created_at: string;
  updated_at: string;
}

export interface ProductionLine {
  id: string;
  factory_id: string;
  name: string;
  material_type: string;
  created_at: string;
  updated_at: string;
}

export interface Camera {
  id: string;
  line_id: string;
  name: string;
  location_label: string | null;
  has_rtsp_url: boolean;
  enabled: boolean;
  sampling_interval_seconds: number;
  status: CameraStatus;
  created_at: string;
  updated_at: string;
}

export interface Defect {
  id: string;
  inspection_id: string;
  defect_type: string;
  yolo_confidence: number;
  bbox_x: number | null;
  bbox_y: number | null;
  bbox_w: number | null;
  bbox_h: number | null;
  vlm_confirmed: boolean | null;
  vlm_severity: DefectSeverity | null;
  vlm_description: string | null;
  created_at: string;
}

export interface Inspection {
  id: string;
  camera_id: string;
  captured_at: string;
  frame_s3_key: string | null;
  stage: InspectionStage;
  yolo_flagged: boolean;
  yolo_confidence_max: number | null;
  quality_score: number | null;
  defect_count: number;
  passed: boolean | null;
  created_at: string;
  defects: Defect[];
}

export interface Alert {
  id: string;
  camera_id: string;
  inspection_id: string | null;
  alert_type: AlertType;
  severity: AlertSeverity;
  message: string;
  acknowledged: boolean;
  acknowledged_at: string | null;
  created_at: string;
}

export interface QualityThreshold {
  id: string;
  line_id: string;
  defect_type: string | null;
  max_defects_per_hour: number;
  yolo_confidence_threshold: number;
  severity_filter: string | null;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface DashboardSummary {
  cameras_total: number;
  cameras_online: number;
  cameras_offline: number;
  cameras_unknown: number;
  defects_last_hour: number;
  avg_quality_score: number | null;
  unacknowledged_alerts: number;
}

export interface CameraLiveSummary {
  camera_id: string;
  camera_name: string;
  status: CameraStatus;
  defects_last_hour: number;
  avg_quality_score: number | null;
  last_inspection_at: string | null;
  stream_url: string | null;
}

export interface DefectSummaryItem {
  defect_type: string;
  severity: string | null;
  count: number;
}

export interface DefectSummary {
  camera_id: string;
  window_hours: number;
  total_defects: number;
  by_type: DefectSummaryItem[];
}
