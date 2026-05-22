/**
 * Hook that polls a Celery task until it reaches a terminal state.
 */
import { useEffect, useRef, useState } from "react";
import { api, type TaskStatus } from "@/lib/api";

interface UseTaskPollerOptions {
  taskId: string | null;
  intervalMs?: number;
  maxAttempts?: number;
  onSuccess?: (result: TaskStatus["result"]) => void;
  onFailure?: () => void;
}

export function useTaskPoller({
  taskId,
  intervalMs = 3000,
  maxAttempts = 60,
  onSuccess,
  onFailure,
}: UseTaskPollerOptions) {
  const [status, setStatus] = useState<TaskStatus["status"] | null>(null);
  const [progress, setProgress] = useState(0);
  const attempts = useRef(0);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    if (!taskId) return;

    attempts.current = 0;

    intervalRef.current = setInterval(async () => {
      attempts.current += 1;

      try {
        const task = await api.getTaskStatus(taskId);
        setStatus(task.status);
        setProgress(task.progress ?? 0);

        if (task.status === "SUCCESS") {
          clearInterval(intervalRef.current!);
          onSuccess?.(task.result);
        } else if (task.status === "FAILURE") {
          clearInterval(intervalRef.current!);
          onFailure?.();
        }
      } catch {
        // network hiccup — keep polling
      }

      if (attempts.current >= maxAttempts) {
        clearInterval(intervalRef.current!);
        onFailure?.();
      }
    }, intervalMs);

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [taskId]);

  return { status, progress };
}
