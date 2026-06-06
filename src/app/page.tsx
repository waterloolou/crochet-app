"use client";

import { useState } from "react";
import YarnEntryRow from "@/components/YarnEntry";
import HookSelector from "@/components/HookSelector";
import ProjectCard from "@/components/ProjectCard";
import type { CrochetInput, YarnEntry, ProjectSuggestion, SkillLevel, ProjectCategory } from "@/types/crochet";

const DEFAULT_YARN = (): YarnEntry => ({
  id: crypto.randomUUID(),
  weight: "worsted",
  yards: 200,
  color: "",
  fiber: "",
});

export default function Home() {
  const [yarns, setYarns] = useState<YarnEntry[]>([DEFAULT_YARN()]);
  const [hookSizes, setHookSizes] = useState<string[]>([]);
  const [skillLevel, setSkillLevel] = useState<SkillLevel>("beginner");
  const [category, setCategory] = useState<ProjectCategory>("any");
  const [hasStuffing, setHasStuffing] = useState(false);
  const [hasStitchMarkers, setHasStitchMarkers] = useState(false);
  const [hasYarnNeedle, setHasYarnNeedle] = useState(true);

  const [loading, setLoading] = useState(false);
  const [projects, setProjects] = useState<ProjectSuggestion[]>([]);
  const [error, setError] = useState<string | null>(null);

  const addYarn = () => setYarns((prev) => [...prev, DEFAULT_YARN()]);

  const updateYarn = (index: number, updated: YarnEntry) =>
    setYarns((prev) => prev.map((y, i) => (i === index ? updated : y)));

  const removeYarn = (index: number) =>
    setYarns((prev) => prev.filter((_, i) => i !== index));

  const handleSubmit = async () => {
    const invalid = yarns.some((y) => !y.weight || !y.yards || y.yards < 1);
    if (invalid) {
      setError("Please fill in the yarn weight and yards for each yarn entry.");
      return;
    }

    setError(null);
    setLoading(true);
    setProjects([]);

    const input: CrochetInput = {
      yarns,
      hookSizes,
      skillLevel,
      category,
      hasStuffing,
      hasStitchMarkers,
      hasYarnNeedle,
    };

    try {
      const res = await fetch("/api/suggestions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(input),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.error ?? "Something went wrong. Please try again.");
        return;
      }

      setProjects(data.projects ?? []);
    } catch {
      setError("Network error. Please check your connection and try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-rose-50 via-pink-50 to-purple-50">
      <div className="max-w-3xl mx-auto px-4 py-10">
        {/* Header */}
        <div className="text-center mb-10">
          <div className="text-5xl mb-3">🧶</div>
          <h1 className="text-4xl font-bold text-gray-900 tracking-tight">Crochet Project Finder</h1>
          <p className="text-gray-500 mt-2 text-base">
            Tell us what yarn and hooks you have — we&apos;ll suggest 10 things you can make, complete with instructions.
          </p>
        </div>

        {/* Form */}
        <div className="bg-white rounded-3xl shadow-md border border-gray-100 p-6 space-y-7">

          {/* Yarn Section */}
          <div className="space-y-3">
            <h2 className="text-lg font-semibold text-gray-800">Your Yarn Stash</h2>
            {yarns.map((yarn, i) => (
              <YarnEntryRow
                key={yarn.id}
                entry={yarn}
                index={i}
                onUpdate={(updated) => updateYarn(i, updated)}
                onRemove={() => removeYarn(i)}
                canRemove={yarns.length > 1}
              />
            ))}
            <button
              onClick={addYarn}
              className="text-sm text-rose-600 hover:text-rose-800 font-medium underline underline-offset-2"
            >
              + Add another yarn
            </button>
          </div>

          {/* Hooks */}
          <HookSelector selected={hookSizes} onChange={setHookSizes} />

          {/* Skill + Category */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Skill Level</label>
              <div className="flex gap-2">
                {(["beginner", "intermediate", "advanced"] as SkillLevel[]).map((level) => (
                  <button
                    key={level}
                    type="button"
                    onClick={() => setSkillLevel(level)}
                    className={`flex-1 py-2 rounded-xl text-sm font-medium border transition-all capitalize ${
                      skillLevel === level
                        ? "bg-rose-500 border-rose-500 text-white shadow-sm"
                        : "bg-white border-gray-300 text-gray-600 hover:border-rose-300"
                    }`}
                  >
                    {level}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Project Type</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value as ProjectCategory)}
                className="w-full border border-gray-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-rose-400 bg-white"
              >
                <option value="any">Any / Surprise me</option>
                <option value="home-decor">Home Decor</option>
                <option value="wearables">Wearables</option>
                <option value="toys">Amigurumi / Toys</option>
                <option value="accessories">Accessories / Bags</option>
                <option value="baby">Baby Items</option>
              </select>
            </div>
          </div>

          {/* Extra Tools */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Extra Tools You Have</label>
            <div className="flex flex-wrap gap-3">
              {[
                { key: "hasYarnNeedle", label: "Yarn / Tapestry Needle", state: hasYarnNeedle, set: setHasYarnNeedle },
                { key: "hasStitchMarkers", label: "Stitch Markers", state: hasStitchMarkers, set: setHasStitchMarkers },
                { key: "hasStuffing", label: "Polyfill / Stuffing", state: hasStuffing, set: setHasStuffing },
              ].map(({ key, label, state, set }) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => set(!state)}
                  className={`px-3 py-1.5 rounded-full text-xs font-medium border transition-all ${
                    state
                      ? "bg-purple-500 border-purple-500 text-white"
                      : "bg-white border-gray-300 text-gray-600 hover:border-purple-300"
                  }`}
                >
                  {state ? "✓ " : ""}{label}
                </button>
              ))}
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl px-4 py-3 text-sm">
              {error}
            </div>
          )}

          {/* Submit */}
          <button
            onClick={handleSubmit}
            disabled={loading}
            className="w-full bg-rose-500 hover:bg-rose-600 disabled:bg-rose-300 text-white font-semibold py-3.5 rounded-2xl transition-all text-base shadow-sm"
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <span className="animate-spin inline-block">🧶</span> Finding your projects…
              </span>
            ) : (
              "Find 10 Projects I Can Make"
            )}
          </button>
        </div>

        {/* Results */}
        {projects.length > 0 && (
          <div className="mt-10 space-y-4">
            <h2 className="text-2xl font-bold text-gray-900">
              10 Projects You Can Make
            </h2>
            <p className="text-sm text-gray-500">Click any card to expand the full instructions.</p>
            {projects.map((project, i) => (
              <ProjectCard key={i} project={project} index={i} />
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
