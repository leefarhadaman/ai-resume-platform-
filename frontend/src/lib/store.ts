/**
 * Zustand global state store.
 */
import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Resume, Analysis } from "./api";

interface User {
  id: string;
  email: string;
}

interface AppState {
  // Auth
  user: User | null;
  setUser: (user: User | null) => void;

  // Active resume
  activeResumeId: string | null;
  setActiveResumeId: (id: string | null) => void;

  // Active analysis
  activeAnalysisId: string | null;
  setActiveAnalysisId: (id: string | null) => void;

  // Cached data
  resumes: Resume[];
  setResumes: (resumes: Resume[]) => void;
  upsertResume: (resume: Resume) => void;

  analyses: Analysis[];
  setAnalyses: (analyses: Analysis[]) => void;
  upsertAnalysis: (analysis: Analysis) => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      user: null,
      setUser: (user) => set({ user }),

      activeResumeId: null,
      setActiveResumeId: (id) => set({ activeResumeId: id }),

      activeAnalysisId: null,
      setActiveAnalysisId: (id) => set({ activeAnalysisId: id }),

      resumes: [],
      setResumes: (resumes) => set({ resumes }),
      upsertResume: (resume) =>
        set((state) => {
          const idx = state.resumes.findIndex((r) => r.id === resume.id);
          if (idx >= 0) {
            const updated = [...state.resumes];
            updated[idx] = resume;
            return { resumes: updated };
          }
          return { resumes: [resume, ...state.resumes] };
        }),

      analyses: [],
      setAnalyses: (analyses) => set({ analyses }),
      upsertAnalysis: (analysis) =>
        set((state) => {
          const idx = state.analyses.findIndex((a) => a.id === analysis.id);
          if (idx >= 0) {
            const updated = [...state.analyses];
            updated[idx] = analysis;
            return { analyses: updated };
          }
          return { analyses: [analysis, ...state.analyses] };
        }),
    }),
    {
      name: "resume-platform-store",
      partialize: (state) => ({ user: state.user }),
    }
  )
);
