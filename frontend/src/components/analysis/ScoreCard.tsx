"use client";

import { cn, scoreToColor, scoreToLabel } from "@/lib/utils";

interface ScoreCardProps {
  score: number;
  grade: string;
  label?: string;
  size?: "sm" | "md" | "lg";
}

export function ScoreCard({ score, grade, label, size = "md" }: ScoreCardProps) {
  const color =
    score >= 80 ? "#22c55e" : score >= 60 ? "#eab308" : "#ef4444";

  const sizeClasses = {
    sm: "w-16 h-16 border-4 text-2xl",
    md: "w-24 h-24 border-6 text-3xl",
    lg: "w-32 h-32 border-8 text-4xl",
  };

  return (
    <div className="flex flex-col items-center gap-2">
      <div
        className={cn(
          "rounded-full flex flex-col items-center justify-center",
          sizeClasses[size]
        )}
        style={{ borderColor: color, borderWidth: size === "lg" ? 8 : size === "md" ? 6 : 4 }}
      >
        <span className="font-bold leading-none" style={{ color }}>
          {score}
        </span>
        <span className="text-xs font-semibold text-slate-500">{grade}</span>
      </div>
      {label && (
        <span className={cn("text-sm font-medium", scoreToColor(score))}>
          {label ?? scoreToLabel(score)}
        </span>
      )}
    </div>
  );
}
