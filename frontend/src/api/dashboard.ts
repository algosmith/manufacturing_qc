import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "./client";
import type { CameraLiveSummary, DashboardSummary } from "../types";

export const useDashboardSummary = () =>
  useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: () => apiFetch<DashboardSummary>("/dashboard/summary"),
    refetchInterval: 15_000,
  });

export const useCameraLiveSummaries = () =>
  useQuery({
    queryKey: ["camera-live-summaries"],
    queryFn: () => apiFetch<CameraLiveSummary[]>("/dashboard/cameras"),
    refetchInterval: 10_000,
  });
