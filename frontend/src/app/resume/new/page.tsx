"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useDropzone } from "react-dropzone";
import { Upload, FileText, Loader2, CheckCircle, AlertCircle } from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

type UploadState = "idle" | "uploading" | "processing" | "done" | "error";

export default function NewResumePage() {
  const router = useRouter();
  const upsertResume = useAppStore((s) => s.upsertResume);
  const [state, setState] = useState<UploadState>("idle");
  const [fileName, setFileName] = useState("");
  const [error, setError] = useState("");
  const [resumeId, setResumeId] = useState("");

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (!file) return;

      setFileName(file.name);
      setState("uploading");
      setError("");

      try {
        const { resume_id, task_id } = await api.uploadResume(file);
        setResumeId(resume_id);
        setState("processing");

        // Poll for completion
        let attempts = 0;
        const poll = setInterval(async () => {
          attempts++;
          try {
            const resume = await api.getResume(resume_id);
            if (resume.status === "parsed") {
              clearInterval(poll);
              upsertResume(resume);
              setState("done");
            } else if (resume.status === "failed") {
              clearInterval(poll);
              setState("error");
              setError("Resume parsing failed. Please try a different file.");
            }
          } catch {
            // keep polling
          }
          if (attempts > 60) {
            clearInterval(poll);
            setState("error");
            setError("Parsing timed out. Please try again.");
          }
        }, 3000);
      } catch (err: unknown) {
        const msg =
          (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
          "Upload failed. Please try again.";
        setError(msg);
        setState("error");
      }
    },
    [upsertResume]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
    disabled: state !== "idle" && state !== "error",
  });

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center px-4">
      <div className="w-full max-w-lg">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-slate-900">Upload your resume</h1>
          <p className="text-slate-500 mt-2">PDF or DOCX, up to 10MB</p>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-8 shadow-sm">
          {state === "idle" || state === "error" ? (
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors ${
                isDragActive
                  ? "border-blue-400 bg-blue-50"
                  : "border-slate-300 hover:border-blue-400 hover:bg-slate-50"
              }`}
            >
              <input {...getInputProps()} />
              <Upload className="w-10 h-10 text-slate-400 mx-auto mb-4" />
              {isDragActive ? (
                <p className="text-blue-600 font-medium">Drop your resume here</p>
              ) : (
                <>
                  <p className="font-medium text-slate-700 mb-1">
                    Drag & drop your resume here
                  </p>
                  <p className="text-sm text-slate-400">or click to browse files</p>
                </>
              )}
            </div>
          ) : state === "uploading" ? (
            <div className="text-center py-8">
              <Loader2 className="w-10 h-10 text-blue-600 animate-spin mx-auto mb-4" />
              <p className="font-medium text-slate-700">Uploading {fileName}…</p>
            </div>
          ) : state === "processing" ? (
            <div className="text-center py-8">
              <div className="relative w-16 h-16 mx-auto mb-4">
                <Loader2 className="w-16 h-16 text-blue-600 animate-spin" />
                <FileText className="w-6 h-6 text-blue-600 absolute inset-0 m-auto" />
              </div>
              <p className="font-medium text-slate-700">Parsing your resume with AI…</p>
              <p className="text-sm text-slate-400 mt-1">This usually takes 10–30 seconds</p>
            </div>
          ) : (
            <div className="text-center py-8">
              <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-4" />
              <p className="font-semibold text-slate-900 mb-1">Resume parsed successfully!</p>
              <p className="text-sm text-slate-500 mb-6">{fileName}</p>
              <div className="flex gap-3 justify-center">
                <button
                  onClick={() => router.push(`/resume/${resumeId}`)}
                  className="px-5 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg font-medium text-sm transition-colors"
                >
                  View & edit
                </button>
                <button
                  onClick={() => router.push(`/analyze?resumeId=${resumeId}`)}
                  className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium text-sm transition-colors"
                >
                  Analyze against a job
                </button>
              </div>
            </div>
          )}

          {error && (
            <div className="mt-4 flex items-start gap-2 bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg px-4 py-3">
              <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
              {error}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
