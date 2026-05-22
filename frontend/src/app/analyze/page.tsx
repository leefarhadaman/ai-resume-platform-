"use client";

import { useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Loader2, BarChart3, Link2, FileText } from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

type Step = "input" | "processing" | "done";

export default function AnalyzePage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { resumes, upsertAnalysis } = useAppStore();

  const [step, setStep] = useState<Step>("input");
  const [resumeId, setResumeId] = useState(searchParams.get("resumeId") ?? "");
  const [jdSource, setJdSource] = useState<"text" | "url">("text");
  const [jdInput, setJdInput] = useState("");
  const [error, setError] = useState("");

  const parsedResumes = resumes.filter((r) => r.status === "parsed");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (!resumeId) {
      setError("Please select a resume.");
      return;
    }
    if (!jdInput.trim()) {
      setError("Please enter a job description.");
      return;
    }

    setStep("processing");

    try {
      // 1. Extract JD
      const { job_id } = await api.extractJob(jdSource, jdInput);

      // 2. Poll until JD is extracted
      let jobReady = false;
      for (let i = 0; i < 30; i++) {
        await new Promise((r) => setTimeout(r, 3000));
        const job = await api.getJob(job_id);
        if (job.status === "extracted") {
          jobReady = true;
          break;
        }
        if (job.status === "failed") break;
      }

      if (!jobReady) {
        setError("Job description extraction failed. Please try again.");
        setStep("input");
        return;
      }

      // 3. Run analysis
      const { analysis_id } = await api.runAnalysis(resumeId, job_id);

      // 4. Poll until analysis is complete
      for (let i = 0; i < 40; i++) {
        await new Promise((r) => setTimeout(r, 3000));
        const analysis = await api.getAnalysis(analysis_id);
        if (analysis.status === "completed") {
          upsertAnalysis(analysis);
          router.push(`/analyze/${analysis_id}`);
          return;
        }
        if (analysis.status === "failed") break;
      }

      setError("Analysis failed. Please try again.");
      setStep("input");
    } catch {
      setError("Something went wrong. Please try again.");
      setStep("input");
    }
  };

  if (step === "processing") {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="text-center">
          <div className="relative w-20 h-20 mx-auto mb-6">
            <Loader2 className="w-20 h-20 text-blue-600 animate-spin" />
            <BarChart3 className="w-8 h-8 text-blue-600 absolute inset-0 m-auto" />
          </div>
          <h2 className="text-xl font-semibold text-slate-900 mb-2">Analyzing your resume…</h2>
          <p className="text-slate-500 text-sm">
            Extracting job requirements, scoring compatibility, generating recommendations.
            <br />
            This takes 30–90 seconds.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
      <div className="w-full max-w-2xl">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-slate-900">Analyze resume vs. job</h1>
          <p className="text-slate-500 mt-2">
            Get your ATS compatibility score and improvement recommendations.
          </p>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-8 shadow-sm">
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Resume selector */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Select resume
              </label>
              {parsedResumes.length === 0 ? (
                <div className="text-sm text-slate-500 bg-slate-50 rounded-lg p-4 border border-slate-200">
                  No parsed resumes found.{" "}
                  <a href="/resume/new" className="text-blue-600 hover:underline">
                    Upload one first.
                  </a>
                </div>
              ) : (
                <select
                  value={resumeId}
                  onChange={(e) => setResumeId(e.target.value)}
                  className="w-full px-3.5 py-2.5 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Choose a resume…</option>
                  {parsedResumes.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.name}
                    </option>
                  ))}
                </select>
              )}
            </div>

            {/* JD source toggle */}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Job description
              </label>
              <div className="flex gap-2 mb-3">
                {(["text", "url"] as const).map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => setJdSource(s)}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                      jdSource === s
                        ? "bg-blue-600 text-white"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {s === "text" ? (
                      <FileText className="w-3.5 h-3.5" />
                    ) : (
                      <Link2 className="w-3.5 h-3.5" />
                    )}
                    {s === "text" ? "Paste text" : "Job URL"}
                  </button>
                ))}
              </div>

              {jdSource === "text" ? (
                <textarea
                  value={jdInput}
                  onChange={(e) => setJdInput(e.target.value)}
                  rows={8}
                  className="w-full px-3.5 py-2.5 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                  placeholder="Paste the full job description here…"
                  data-testid="jd-input"
                />
              ) : (
                <input
                  type="url"
                  value={jdInput}
                  onChange={(e) => setJdInput(e.target.value)}
                  className="w-full px-3.5 py-2.5 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="https://www.linkedin.com/jobs/view/..."
                />
              )}
            </div>

            {error && (
              <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg px-4 py-3">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={parsedResumes.length === 0}
              className="w-full flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-3 rounded-lg transition-colors"
              data-testid="analyze-button"
            >
              <BarChart3 className="w-4 h-4" />
              Analyze Match
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
