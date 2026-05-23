import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "./client";
import type { QualityThreshold } from "../types";

export const useThresholds = (lineId: string | null) =>
  useQuery({
    queryKey: ["thresholds", lineId],
    queryFn: () => apiFetch<QualityThreshold[]>(`/lines/${lineId}/thresholds`),
    enabled: !!lineId,
  });

export const useCreateThreshold = (lineId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: Partial<QualityThreshold>) =>
      apiFetch<QualityThreshold>(`/lines/${lineId}/thresholds`, {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["thresholds", lineId] }),
  });
};

export const useDeleteThreshold = (lineId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (thresholdId: string) =>
      apiFetch<void>(`/thresholds/${thresholdId}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["thresholds", lineId] }),
  });
};
