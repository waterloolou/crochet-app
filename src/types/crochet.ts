export type YarnWeight =
  | "lace"
  | "fingering"
  | "sport"
  | "dk"
  | "worsted"
  | "aran"
  | "bulky"
  | "super-bulky"
  | "jumbo";

export type SkillLevel = "beginner" | "intermediate" | "advanced";

export type ProjectCategory =
  | "any"
  | "home-decor"
  | "wearables"
  | "toys"
  | "accessories"
  | "baby";

export interface YarnEntry {
  id: string;
  weight: YarnWeight;
  yards: number;
  color?: string;
  fiber?: string;
}

export interface CrochetInput {
  yarns: YarnEntry[];
  hookSizes: string[];
  skillLevel: SkillLevel;
  category: ProjectCategory;
  hasStuffing: boolean;
  hasStitchMarkers: boolean;
  hasYarnNeedle: boolean;
}

export interface ProjectSuggestion {
  title: string;
  difficulty: SkillLevel;
  yarnRequired: string;
  hookRequired: string;
  timeEstimate: string;
  description: string;
  materials: string[];
  instructions: string[];
  tips: string[];
  stitchesUsed: string[];
}

export interface SuggestionsResponse {
  projects: ProjectSuggestion[];
}
