"use client";

import { YARN_WEIGHTS } from "@/lib/crochetData";
import type { YarnEntry } from "@/types/crochet";

interface Props {
  entry: YarnEntry;
  index: number;
  onUpdate: (updated: YarnEntry) => void;
  onRemove: () => void;
  canRemove: boolean;
}

export default function YarnEntryRow({ entry, index, onUpdate, onRemove, canRemove }: Props) {
  return (
    <div className="bg-rose-50 border border-rose-200 rounded-xl p-4 space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold text-rose-700">Yarn #{index + 1}</span>
        {canRemove && (
          <button
            onClick={onRemove}
            className="text-rose-400 hover:text-rose-600 text-xs underline"
          >
            Remove
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Yarn Weight *</label>
          <select
            value={entry.weight}
            onChange={(e) => onUpdate({ ...entry, weight: e.target.value as YarnEntry["weight"] })}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-rose-400 bg-white"
          >
            {YARN_WEIGHTS.map((w) => (
              <option key={w.value} value={w.value}>
                {w.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Yards Available *</label>
          <input
            type="number"
            min={1}
            max={10000}
            value={entry.yards || ""}
            onChange={(e) => onUpdate({ ...entry, yards: Number(e.target.value) })}
            placeholder="e.g. 220"
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-rose-400"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Color (optional)</label>
          <input
            type="text"
            value={entry.color || ""}
            onChange={(e) => onUpdate({ ...entry, color: e.target.value })}
            placeholder="e.g. Dusty Rose"
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-rose-400"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Fiber (optional)</label>
          <input
            type="text"
            value={entry.fiber || ""}
            onChange={(e) => onUpdate({ ...entry, fiber: e.target.value })}
            placeholder="e.g. 100% cotton"
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-rose-400"
          />
        </div>
      </div>
    </div>
  );
}
