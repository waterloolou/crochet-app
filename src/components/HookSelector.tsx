"use client";

import { HOOK_SIZES } from "@/lib/crochetData";

interface Props {
  selected: string[];
  onChange: (hooks: string[]) => void;
}

export default function HookSelector({ selected, onChange }: Props) {
  const toggle = (label: string) => {
    onChange(
      selected.includes(label) ? selected.filter((h) => h !== label) : [...selected, label]
    );
  };

  return (
    <div>
      <label className="block text-sm font-semibold text-gray-700 mb-2">
        Crochet Hooks You Have
        <span className="text-gray-400 font-normal ml-1">(select all that apply)</span>
      </label>
      <div className="flex flex-wrap gap-2">
        {HOOK_SIZES.map((hook) => {
          const label = `${hook.metric} (US ${hook.us})`;
          const isSelected = selected.includes(label);
          return (
            <button
              key={hook.us}
              type="button"
              onClick={() => toggle(label)}
              className={`px-3 py-1.5 rounded-full text-xs font-medium border transition-all ${
                isSelected
                  ? "bg-rose-500 border-rose-500 text-white shadow-sm"
                  : "bg-white border-gray-300 text-gray-600 hover:border-rose-300 hover:bg-rose-50"
              }`}
            >
              {hook.metric}
              <span className="ml-1 opacity-70">US {hook.us}</span>
            </button>
          );
        })}
      </div>
      {selected.length === 0 && (
        <p className="text-xs text-amber-600 mt-2">
          Tip: Select your hooks so we can suggest perfectly matched projects.
        </p>
      )}
    </div>
  );
}
