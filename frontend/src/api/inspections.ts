import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "./client";
import type { DefectSummary, Inspection } from "../types";

export const useInspections = (cameraId: string | null, limit = 20) =>
  useQuery({
    queryKey: ["inspections", cameraId, limit],
    queryFn: () =>
      apiFetch<Inspection[]>(`/cameras/${cameraId}/inspections?limit=${limit}`),
    enabled: !!cameraId,
    refetchInterval: 15_000,
  });

export const useDefectSummary = (cameraId: string | null, windowHours = 1) =>
  useQuery({
    queryKey: ["defect-summary", cameraId, windowHours],
    queryFn: () =>
      apiFetch<DefectSummary>(
        `/cameras/${cameraId}/defects/summary?window=${windowHours}`
      ),
    enabled: !!cameraId,
    refetchInterval: 30_000,
  });
