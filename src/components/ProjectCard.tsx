"use client";

import { useState } from "react";
import type { ProjectSuggestion } from "@/types/crochet";

const DIFFICULTY_COLORS: Record<string, string> = {
  beginner: "bg-green-100 text-green-700 border-green-200",
  intermediate: "bg-yellow-100 text-yellow-700 border-yellow-200",
  advanced: "bg-red-100 text-red-700 border-red-200",
};

interface Props {
  project: ProjectSuggestion;
  index: number;
}

export default function ProjectCard({ project, index }: Props) {
  const [open, setOpen] = useState(false);

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden transition-all hover:shadow-md">
      <button
        className="w-full text-left px-5 py-4"
        onClick={() => setOpen((o) => !o)}
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-3">
            <span className="flex-shrink-0 w-8 h-8 rounded-full bg-rose-100 text-rose-600 flex items-center justify-center text-sm font-bold">
              {index + 1}
            </span>
            <div>
              <h3 className="font-semibold text-gray-900 text-base leading-snug">{project.title}</h3>
              <div className="flex flex-wrap gap-2 mt-1.5">
                <span
                  className={`text-xs px-2 py-0.5 rounded-full border font-medium ${DIFFICULTY_COLORS[project.difficulty] ?? DIFFICULTY_COLORS.beginner}`}
                >
                  {project.difficulty}
                </span>
                <span className="text-xs text-gray-500">{project.timeEstimate}</span>
                <span className="text-xs text-gray-500">{project.yarnRequired}</span>
              </div>
            </div>
          </div>
          <span className="text-gray-400 text-lg flex-shrink-0 mt-0.5">{open ? "▲" : "▼"}</span>
        </div>
        <p className="text-sm text-gray-600 mt-2 ml-11 leading-relaxed">{project.description}</p>
      </button>

      {open && (
        <div className="border-t border-gray-100 px-5 pb-5 space-y-5">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-4">
            <InfoBox label="Hook" value={project.hookRequired} />
            <InfoBox label="Yarn" value={project.yarnRequired} />
            <InfoBox label="Time" value={project.timeEstimate} />
          </div>

          <Section title="Materials Needed">
            <ul className="list-disc list-inside space-y-1">
              {project.materials.map((m, i) => (
                <li key={i} className="text-sm text-gray-700">{m}</li>
              ))}
            </ul>
          </Section>

          <Section title="Stitches Used">
            <div className="flex flex-wrap gap-2">
              {project.stitchesUsed.map((s, i) => (
                <span key={i} className="bg-purple-50 border border-purple-200 text-purple-700 text-xs px-2.5 py-1 rounded-full">
                  {s}
                </span>
              ))}
            </div>
          </Section>

          <Section title="Instructions">
            <ol className="space-y-2.5">
              {project.instructions.map((step, i) => (
                <li key={i} className="flex gap-3 text-sm text-gray-700">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-rose-500 text-white flex items-center justify-center text-xs font-bold mt-0.5">
                    {i + 1}
                  </span>
                  <span className="leading-relaxed">{step.replace(/^Step \d+:\s*/i, "")}</span>
                </li>
              ))}
            </ol>
          </Section>

          {project.tips.length > 0 && (
            <Section title="Pro Tips">
              <ul className="space-y-1.5">
                {project.tips.map((tip, i) => (
                  <li key={i} className="flex gap-2 text-sm text-gray-700">
                    <span className="text-amber-500 flex-shrink-0">✦</span>
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </Section>
          )}
        </div>
      )}
    </div>
  );
}

function InfoBox({ label, value }: { label: string; value: string }) {
  return (
    <div className="bg-gray-50 rounded-xl p-3">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">{label}</p>
      <p className="text-sm text-gray-800 mt-0.5 font-medium">{value}</p>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h4 className="text-sm font-semibold text-gray-800 mb-2 uppercase tracking-wide">{title}</h4>
      {children}
    </div>
  );
}
