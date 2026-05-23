import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "./client";
import type { Alert } from "../types";

export const useAlerts = (acknowledged?: boolean) =>
  useQuery({
    queryKey: ["alerts", acknowledged],
    queryFn: () => {
      const qs = acknowledged !== undefined ? `?acknowledged=${acknowledged}` : "";
      return apiFetch<Alert[]>(`/alerts${qs}`);
    },
    refetchInterval: 10_000,
  });

export const useAcknowledgeAlert = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (alertId: string) =>
      apiFetch<Alert>(`/alerts/${alertId}/acknowledge`, { method: "POST" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alerts"] }),
  });
};
