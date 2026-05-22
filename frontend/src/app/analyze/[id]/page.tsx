"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, Tooltip, Cell,
} from "recharts";
import { ArrowLeft, Download, Loader2, CheckCircle, AlertTriangle, Info } from "lucide-react";
import { api, type Analysis } from "@/lib/api";
import { useAppStore } from "@/lib/store";
import { cn, scoreToColor, scoreToLabel, priorityToColor } from "@/lib/utils";

const DIMENSION_LABELS: Record<string, string> = {
  keyword_coverage: "Keywords",
  skill_alignment: "Skills",
  experience_fit: "Experience",
  project_relevance: "Projects",
  education_match: "Education",
  formatting_score: "Formatting",
};

export default function AnalysisResultPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { analyses, upsertAnalysis } = useAppStore();
  const [analysis, setAnalysis] = useState<Analysis | null>(
    analyses.find((a) => a.id === id) ?? null
  );
  const [loading, setLoading] = useState(!analysis);

  useEffect(() => {
    if (analysis?.status === "completed") return;
    setLoading(true);
    api
      .getAnalysis(id)
      .then((data) => {
        setAnalysis(data);
        upsertAnalysis(data);
      })
      .finally(() => setLoading(false));
  }, [id]);

  if (loading || !analysis) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  const score = analysis.score;
  if (!score) {
    return (
      <div className="min-h-screen flex items-center justify-center text-slate-500">
        Analysis is still processing…
      </div>
    );
  }

  const radarData = Object.entries(score.dimensions).map(([key, dim]) => ({
    subject: DIMENSION_LABELS[key] ?? key,
    score: dim.score,
    fullMark: 100,
  }));

  const barData = Object.entries(score.dimensions).map(([key, dim]) => ({
    name: DIMENSION_LABELS[key] ?? key,
    score: dim.score,
  }));

  const scoreColor =
    score.overall >= 80 ? "#22c55e" : score.overall >= 60 ? "#eab308" : "#ef4444";

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-8 py-4 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <button
            onClick={() => router.back()}
            className="flex items-center gap-2 text-slate-600 hover:text-slate-900 text-sm font-medium"
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>
          <h1 className="font-semibold text-slate-900">ATS Analysis Results</h1>
          <div className="w-16" />
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-8 py-10 space-y-8">
        {/* Overall score hero */}
        <div className="bg-white rounded-2xl border border-slate-200 p-8 flex flex-col md:flex-row items-center gap-8">
          {/* Score circle */}
          <div className="flex-shrink-0 text-center">
            <div
              className="w-32 h-32 rounded-full border-8 flex flex-col items-center justify-center"
              style={{ borderColor: scoreColor }}
              data-testid="overall-score"
            >
              <span className="text-4xl font-bold" style={{ color: scoreColor }}>
                {score.overall}
              </span>
              <span className="text-sm font-semibold text-slate-500">{score.grade}</span>
            </div>
            <p className="mt-2 text-sm font-medium text-slate-600">
              {scoreToLabel(score.overall)}
            </p>
          </div>

          {/* Verdict */}
          <div className="flex-1">
            <h2 className="text-xl font-bold text-slate-900 mb-2">ATS Compatibility Score</h2>
            <p className="text-slate-600 leading-relaxed">{score.ats_verdict}</p>
          </div>
        </div>

        {/* Charts row */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Radar */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6">
            <h3 className="font-semibold text-slate-900 mb-4">Score Breakdown</h3>
            <ResponsiveContainer width="100%" height={260}>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12 }} />
                <Radar
                  name="Score"
                  dataKey="score"
                  stroke="#3b82f6"
                  fill="#3b82f6"
                  fillOpacity={0.25}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          {/* Bar chart */}
          <div className="bg-white rounded-2xl border border-slate-200 p-6">
            <h3 className="font-semibold text-slate-900 mb-4">Dimension Scores</h3>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={barData} layout="vertical" margin={{ left: 16 }}>
                <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={80} />
                <Tooltip formatter={(v: number) => [`${v}%`, "Score"]} />
                <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                  {barData.map((entry) => (
                    <Cell
                      key={entry.name}
                      fill={
                        entry.score >= 80
                          ? "#22c55e"
                          : entry.score >= 60
                          ? "#eab308"
                          : "#ef4444"
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Dimension detail cards */}
        <div>
          <h3 className="font-semibold text-slate-900 mb-4">Dimension Details</h3>
          <div className="grid md:grid-cols-2 gap-4">
            {Object.entries(score.dimensions).map(([key, dim]) => (
              <div
                key={key}
                className="bg-white rounded-xl border border-slate-200 p-5"
                data-testid={`dimension-${key}`}
              >
                <div className="flex items-center justify-between mb-3">
                  <span className="font-medium text-slate-800">
                    {DIMENSION_LABELS[key] ?? key}
                  </span>
                  <span className={cn("font-bold text-lg", scoreToColor(dim.score))}>
                    {dim.score}%
                  </span>
                </div>
                {/* Progress bar */}
                <div className="w-full bg-slate-100 rounded-full h-2 mb-3">
                  <div
                    className="h-2 rounded-full transition-all"
                    style={{
                      width: `${dim.score}%`,
                      backgroundColor:
                        dim.score >= 80 ? "#22c55e" : dim.score >= 60 ? "#eab308" : "#ef4444",
                    }}
                  />
                </div>
                {dim.missing_skills?.length > 0 && (
                  <p className="text-xs text-slate-500">
                    Missing: {dim.missing_skills.slice(0, 4).join(", ")}
                    {dim.missing_skills.length > 4 && ` +${dim.missing_skills.length - 4} more`}
                  </p>
                )}
                {dim.details && (
                  <p className="text-xs text-slate-500 mt-1">{dim.details}</p>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Recommendations */}
        {analysis.recommendations && analysis.recommendations.length > 0 && (
          <div>
            <h3 className="font-semibold text-slate-900 mb-4">
              Recommendations ({analysis.recommendations.length})
            </h3>
            <div className="space-y-3">
              {analysis.recommendations.map((rec, i) => (
                <div
                  key={i}
                  className="bg-white rounded-xl border border-slate-200 p-5"
                  data-testid="recommendation-item"
                >
                  <div className="flex items-start gap-3">
                    <div className="mt-0.5">
                      {rec.priority === "high" ? (
                        <AlertTriangle className="w-4 h-4 text-red-500" />
                      ) : rec.priority === "medium" ? (
                        <Info className="w-4 h-4 text-yellow-500" />
                      ) : (
                        <CheckCircle className="w-4 h-4 text-blue-500" />
                      )}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-medium text-slate-900">{rec.title}</span>
                        <span
                          className={cn(
                            "text-xs font-medium px-2 py-0.5 rounded-full border",
                            priorityToColor(rec.priority)
                          )}
                          data-testid="priority-badge"
                        >
                          {rec.priority}
                        </span>
                      </div>
                      <p className="text-sm text-slate-600 mb-2">{rec.description}</p>
                      <p className="text-sm text-blue-700 bg-blue-50 rounded-lg px-3 py-2">
                        💡 {rec.action}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
