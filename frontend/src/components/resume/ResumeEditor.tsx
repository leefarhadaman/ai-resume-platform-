"use client";

import { useState } from "react";
import { useForm, useFieldArray } from "react-hook-form";
import { Plus, Trash2, Save, Loader2 } from "lucide-react";
import { api, type ResumeData } from "@/lib/api";

interface ResumeEditorProps {
  resumeId: string;
  initialData: ResumeData;
  onSaved?: () => void;
}

export function ResumeEditor({ resumeId, initialData, onSaved }: ResumeEditorProps) {
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const { register, control, handleSubmit, formState: { isDirty } } = useForm<ResumeData>({
    defaultValues: initialData,
  });

  const { fields: expFields, append: appendExp, remove: removeExp } = useFieldArray({
    control,
    name: "experience",
  });

  const { fields: eduFields, append: appendEdu, remove: removeEdu } = useFieldArray({
    control,
    name: "education",
  });

  const onSubmit = async (data: ResumeData) => {
    setSaving(true);
    try {
      await api.updateResume(resumeId, data);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
      onSaved?.();
    } catch {
      alert("Failed to save. Please try again.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-8">
      {/* Contact */}
      <section>
        <h3 className="font-semibold text-slate-900 mb-4 text-lg">Contact Information</h3>
        <div className="grid grid-cols-2 gap-4">
          {(["name", "email", "phone", "linkedin", "github", "location"] as const).map((field) => (
            <div key={field}>
              <label className="block text-xs font-medium text-slate-500 mb-1 capitalize">
                {field}
              </label>
              <input
                {...register(`contact.${field}`)}
                className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          ))}
        </div>
      </section>

      {/* Summary */}
      <section>
        <h3 className="font-semibold text-slate-900 mb-3 text-lg">Professional Summary</h3>
        <textarea
          {...register("summary")}
          rows={4}
          className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
        />
      </section>

      {/* Skills */}
      <section>
        <h3 className="font-semibold text-slate-900 mb-3 text-lg">Skills</h3>
        <p className="text-xs text-slate-400 mb-2">Comma-separated list</p>
        <input
          {...register("skills", {
            setValueAs: (v) => (typeof v === "string" ? v.split(",").map((s) => s.trim()).filter(Boolean) : v),
          })}
          defaultValue={initialData.skills.join(", ")}
          className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Python, FastAPI, PostgreSQL, Docker…"
        />
      </section>

      {/* Experience */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-slate-900 text-lg">Experience</h3>
          <button
            type="button"
            onClick={() =>
              appendExp({ title: "", company: "", start_date: "", end_date: "", bullets: [] })
            }
            className="flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-700 font-medium"
          >
            <Plus className="w-4 h-4" /> Add position
          </button>
        </div>
        <div className="space-y-6">
          {expFields.map((field, idx) => (
            <div key={field.id} className="border border-slate-200 rounded-xl p-5 relative">
              <button
                type="button"
                onClick={() => removeExp(idx)}
                className="absolute top-4 right-4 text-slate-400 hover:text-red-500"
                aria-label="Remove position"
              >
                <Trash2 className="w-4 h-4" />
              </button>
              <div className="grid grid-cols-2 gap-3 mb-3">
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Title</label>
                  <input
                    {...register(`experience.${idx}.title`)}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Company</label>
                  <input
                    {...register(`experience.${idx}.company`)}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Start date</label>
                  <input
                    {...register(`experience.${idx}.start_date`)}
                    placeholder="2021-03"
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">End date</label>
                  <input
                    {...register(`experience.${idx}.end_date`)}
                    placeholder="present"
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  Bullet points (one per line)
                </label>
                <textarea
                  {...register(`experience.${idx}.bullets`, {
                    setValueAs: (v) =>
                      typeof v === "string"
                        ? v.split("\n").map((s) => s.trim()).filter(Boolean)
                        : v,
                  })}
                  defaultValue={(initialData.experience[idx]?.bullets ?? []).join("\n")}
                  rows={4}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                />
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Education */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-slate-900 text-lg">Education</h3>
          <button
            type="button"
            onClick={() => appendEdu({ degree: "", school: "", year: null, gpa: "" })}
            className="flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-700 font-medium"
          >
            <Plus className="w-4 h-4" /> Add education
          </button>
        </div>
        <div className="space-y-4">
          {eduFields.map((field, idx) => (
            <div key={field.id} className="border border-slate-200 rounded-xl p-5 relative">
              <button
                type="button"
                onClick={() => removeEdu(idx)}
                className="absolute top-4 right-4 text-slate-400 hover:text-red-500"
                aria-label="Remove education"
              >
                <Trash2 className="w-4 h-4" />
              </button>
              <div className="grid grid-cols-3 gap-3">
                <div className="col-span-2">
                  <label className="block text-xs font-medium text-slate-500 mb-1">Degree</label>
                  <input
                    {...register(`education.${idx}.degree`)}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Year</label>
                  <input
                    {...register(`education.${idx}.year`, { valueAsNumber: true })}
                    type="number"
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div className="col-span-2">
                  <label className="block text-xs font-medium text-slate-500 mb-1">School</label>
                  <input
                    {...register(`education.${idx}.school`)}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Save button */}
      <div className="flex items-center gap-3 pt-4 border-t border-slate-200">
        <button
          type="submit"
          disabled={saving || !isDirty}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium px-6 py-2.5 rounded-lg transition-colors"
        >
          {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          {saving ? "Saving…" : "Save changes"}
        </button>
        {saved && (
          <span className="text-sm text-green-600 font-medium">Saved successfully!</span>
        )}
      </div>
    </form>
  );
}
