/**
 * React Query hooks for resume data fetching.
 */
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, type ResumeData } from "@/lib/api";

export function useResume(resumeId: string | null) {
  return useQuery({
    queryKey: ["resume", resumeId],
    queryFn: () => api.getResume(resumeId!),
    enabled: !!resumeId,
    staleTime: 30_000,
  });
}

export function useUpdateResume(resumeId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: ResumeData) => api.updateResume(resumeId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resume", resumeId] });
    },
  });
}

export function useDeleteResume() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (resumeId: string) => api.deleteResume(resumeId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resumes"] });
    },
  });
}
