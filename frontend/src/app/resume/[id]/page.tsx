"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { Loader2, Download, ArrowLeft } from "lucide-react";
import { api, type Resume } from "@/lib/api";
import { useAppStore } from "@/lib/store";
import { ResumeEditor } from "@/components/resume/ResumeEditor";

export default function ResumeDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { resumes, upsertResume } = useAppStore();
  const [resume, setResume] = useState<Resume | null>(
    resumes.find((r) => r.id === id) ?? null
  );
  const [loading, setLoading] = useState(!resume?.data);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    if (resume?.data) return;
    setLoading(true);
    api
      .getResume(id)
      .then((data) => {
        setResume(data);
        upsertResume(data);
      })
      .finally(() => setLoading(false));
  }, [id]);

  const handleExport = async (format: "docx" | "pdf") => {
    setExporting(true);
    try {
      const blob = await api.exportResume(id, format, "clean_ats");
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `resume.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      alert("Export failed. Please try again.");
    } finally {
      setExporting(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  if (!resume) {
    return (
      <div className="min-h-screen flex items-center justify-center text-slate-500">
        Resume not found.
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-8 py-4 sticky top-0 z-10">
        <div className="max-w-4xl mx-auto flex items-center justify-between">
          <button
            onClick={() => router.push("/dashboard")}
            className="flex items-center gap-2 text-slate-600 hover:text-slate-900 text-sm font-medium"
          >
            <ArrowLeft className="w-4 h-4" />
            Dashboard
          </button>
          <h1 className="font-semibold text-slate-900 truncate max-w-xs">{resume.name}</h1>
          <div className="flex items-center gap-2">
            <button
              onClick={() => handleExport("docx")}
              disabled={exporting}
              className="flex items-center gap-1.5 text-sm text-slate-600 hover:text-slate-900 border border-slate-200 hover:border-slate-300 px-3 py-1.5 rounded-lg transition-colors"
            >
              <Download className="w-3.5 h-3.5" />
              DOCX
            </button>
            <button
              onClick={() => handleExport("pdf")}
              disabled={exporting}
              className="flex items-center gap-1.5 text-sm text-slate-600 hover:text-slate-900 border border-slate-200 hover:border-slate-300 px-3 py-1.5 rounded-lg transition-colors"
            >
              <Download className="w-3.5 h-3.5" />
              PDF
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-8 py-10">
        <div className="bg-white rounded-2xl border border-slate-200 p-8 shadow-sm">
          {resume.data ? (
            <ResumeEditor
              resumeId={id}
              initialData={resume.data}
              onSaved={() => {
                api.getResume(id).then((updated) => {
                  setResume(updated);
                  upsertResume(updated);
                });
              }}
            />
          ) : (
            <div className="text-center py-12 text-slate-400">
              <Loader2 className="w-8 h-8 animate-spin mx-auto mb-3" />
              <p>Resume is still being parsed…</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
