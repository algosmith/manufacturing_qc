import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "./client";
import type { Camera, Factory, ProductionLine } from "../types";

export const useFactories = () =>
  useQuery({
    queryKey: ["factories"],
    queryFn: () => apiFetch<Factory[]>("/factories"),
    refetchInterval: 30_000,
  });

export const useLines = (factoryId: string | null) =>
  useQuery({
    queryKey: ["lines", factoryId],
    queryFn: () => apiFetch<ProductionLine[]>(`/factories/${factoryId}/lines`),
    enabled: !!factoryId,
    refetchInterval: 30_000,
  });

export const useCameras = (lineId: string | null) =>
  useQuery({
    queryKey: ["cameras", lineId],
    queryFn: () => apiFetch<Camera[]>(`/lines/${lineId}/cameras`),
    enabled: !!lineId,
    refetchInterval: 10_000,
  });

export const useCamera = (cameraId: string | null) =>
  useQuery({
    queryKey: ["camera", cameraId],
    queryFn: () => apiFetch<Camera>(`/cameras/${cameraId}`),
    enabled: !!cameraId,
    refetchInterval: 10_000,
  });

export const toggleCamera = (cameraId: string, enable: boolean) =>
  apiFetch<Camera>(`/cameras/${cameraId}/${enable ? "enable" : "disable"}`, { method: "POST" });
