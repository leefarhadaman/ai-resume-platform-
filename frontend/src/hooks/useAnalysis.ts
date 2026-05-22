/**
 * React Query hooks for analysis data fetching.
 */
import { useQuery, useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function useAnalysis(analysisId: string | null) {
  return useQuery({
    queryKey: ["analysis", analysisId],
    queryFn: () => api.getAnalysis(analysisId!),
    enabled: !!analysisId,
    staleTime: 60_000,
  });
}

export function useRunAnalysis() {
  return useMutation({
    mutationFn: ({ resumeId, jobId }: { resumeId: string; jobId: string }) =>
      api.runAnalysis(resumeId, jobId),
  });
}
