"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Plus, FileText, BarChart3, Trash2, Loader2, Brain } from "lucide-react";
import { api, type Resume } from "@/lib/api";
import { useAppStore } from "@/lib/store";
import { formatDate } from "@/lib/utils";

export default function DashboardPage() {
  const router = useRouter();
  const { user, resumes, setResumes } = useAppStore();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) {
      router.push("/login");
      return;
    }
    // In a real app, fetch the list from GET /resume/
    // For now we use the store cache
    setLoading(false);
  }, [user, router]);

  const handleDelete = async (resumeId: string) => {
    if (!confirm("Delete this resume and all its analyses?")) return;
    try {
      await api.deleteResume(resumeId);
      setResumes(resumes.filter((r) => r.id !== resumeId));
    } catch {
      alert("Failed to delete resume.");
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-8 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2 font-bold text-lg text-slate-900">
            <Brain className="w-5 h-5 text-blue-600" />
            Resume Intelligence
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-slate-500">{user?.email}</span>
            <button
              onClick={() => {
                api.logout();
                router.push("/login");
              }}
              className="text-sm text-slate-500 hover:text-slate-700"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-8 py-10">
        {/* Page title */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Your Resumes</h1>
            <p className="text-slate-500 text-sm mt-1">
              Upload a resume to get started with ATS analysis.
            </p>
          </div>
          <Link
            href="/resume/new"
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2.5 rounded-lg font-medium text-sm transition-colors"
          >
            <Plus className="w-4 h-4" />
            Upload resume
          </Link>
        </div>

        {/* Resume list */}
        {resumes.length === 0 ? (
          <div className="text-center py-20 bg-white rounded-2xl border border-slate-200 border-dashed">
            <FileText className="w-12 h-12 text-slate-300 mx-auto mb-4" />
            <h3 className="font-semibold text-slate-700 mb-2">No resumes yet</h3>
            <p className="text-slate-400 text-sm mb-6">
              Upload your first resume to start analyzing it against job descriptions.
            </p>
            <Link
              href="/resume/new"
              className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2.5 rounded-lg font-medium text-sm transition-colors"
            >
              <Plus className="w-4 h-4" />
              Upload resume
            </Link>
          </div>
        ) : (
          <div className="grid gap-4">
            {resumes.map((resume) => (
              <ResumeCard
                key={resume.id}
                resume={resume}
                onDelete={() => handleDelete(resume.id)}
              />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

function ResumeCard({
  resume,
  onDelete,
}: {
  resume: Resume;
  onDelete: () => void;
}) {
  const statusColors: Record<string, string> = {
    parsed: "bg-green-100 text-green-700",
    parsing: "bg-yellow-100 text-yellow-700",
    pending: "bg-slate-100 text-slate-600",
    failed: "bg-red-100 text-red-700",
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 flex items-center justify-between hover:border-slate-300 transition-colors">
      <div className="flex items-center gap-4">
        <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
          <FileText className="w-5 h-5 text-blue-600" />
        </div>
        <div>
          <h3 className="font-semibold text-slate-900">{resume.name}</h3>
          <p className="text-sm text-slate-400">{formatDate(resume.created_at)}</p>
        </div>
        <span
          className={`text-xs font-medium px-2.5 py-1 rounded-full ${
            statusColors[resume.status] ?? statusColors.pending
          }`}
        >
          {resume.status}
        </span>
      </div>

      <div className="flex items-center gap-2">
        <Link
          href={`/analyze?resumeId=${resume.id}`}
          className="flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-700 font-medium px-3 py-1.5 rounded-lg hover:bg-blue-50 transition-colors"
        >
          <BarChart3 className="w-4 h-4" />
          Analyze
        </Link>
        <Link
          href={`/resume/${resume.id}`}
          className="text-sm text-slate-600 hover:text-slate-800 font-medium px-3 py-1.5 rounded-lg hover:bg-slate-50 transition-colors"
        >
          Edit
        </Link>
        <button
          onClick={onDelete}
          className="p-1.5 text-slate-400 hover:text-red-500 rounded-lg hover:bg-red-50 transition-colors"
          aria-label="Delete resume"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
