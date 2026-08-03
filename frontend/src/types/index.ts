// ─── Settings ────────────────────────────────────────────────────────────────

export type GenerationStrategy = 'automatic' | 'cadquery_only' | 'hunyuan3d_only' | 'blender_repair_only';
export type EngineType = GenerationStrategy | 'auto' | 'cadquery' | 'blender';
export type QualityType = 'fast' | 'balanced' | 'accuracy';
export type ThemeType = 'dark' | 'light' | 'system';
export type PreferredAIType = 'codex' | 'antigravity';

/** Stored in localStorage — UI preferences only. No job data. */
export interface Settings {
  generationStrategy: GenerationStrategy;
  defaultEngine: EngineType;
  defaultQuality: QualityType;
  preferredAi: PreferredAIType;
  outputFolder: string;
  theme: ThemeType;

  // Hunyuan3D Service Settings
  hunyuan3dEnabled?: boolean;
  hunyuan3dExecutablePath?: string;
  hunyuan3dStartupCommand?: string;
  hunyuan3dWorkingDirectory?: string;
  hunyuan3dApiBaseUrl?: string;
  hunyuan3dHealthEndpoint?: string;
  hunyuan3dStartupTimeoutSeconds?: number;
  hunyuan3dRetryIntervalSeconds?: number;
  hunyuan3dAutoStartService?: boolean;
  hunyuan3dAutoStopService?: boolean;
}

// ─── Jobs ────────────────────────────────────────────────────────────────────

export type JobStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

/** Request body sent to POST /api/jobs */
export interface JobCreate {
  prompt: string;
  additionalInstructions: string;
  engineMode: EngineType;
  quality: QualityType;
  preferredAi: PreferredAIType;
  imageBase64?: string;
  selectedSkill?: string;
}

/** A single file inside a job's output/ folder */
export interface OutputFile {
  name: string;
  path: string;
  sizeBytes: number;
  extension: string;
  isFinal: boolean;
}

/** Full job metadata returned by GET /api/jobs/{id} */
export interface Job {
  id: string;
  createdAt: string;
  status: JobStatus;
  preferredAi: PreferredAIType;
  engineMode: EngineType;
  selectedEngine: RecommendedEngine | null;
  quality: QualityType;
  prompt: string;
  additionalInstructions: string;
  selectedSkill: string | null;
  inputFiles: string[];
  expectedOutputs: string[];
  generatedOutputs: string[];
  outputFiles: OutputFile[];
  jobFolder: string;
  workspaceMd: string;
}

/** Lightweight summary for list/sidebar views */
export interface JobSummary {
  id: string;
  createdAt: string;
  status: JobStatus;
  engineMode: EngineType;
  quality: QualityType;
  promptPreview: string;
  outputCount: number;
}

/** Minimal status response */
export interface JobStatusResponse {
  id: string;
  status: JobStatus;
}

// ─── Job Inspector ────────────────────────────────────────────────────────────

export type ModelType =
  | 'Cookie Cutter'
  | 'Mechanical Bracket'
  | 'Mechanical Part'
  | 'Storage Box'
  | 'Pipe Adapter'
  | 'Anime Character'
  | 'Fantasy Princess'
  | 'Dragon'
  | 'Cute Animal'
  | 'Miniature'
  | 'Character'
  | 'Statue'
  | 'Bust'
  | 'Lithophane'
  | 'Stamp'
  | 'Relief'
  | 'Logo'
  | 'Gear'
  | 'Enclosure'
  | 'Unknown';

export type GeometryType =
  | 'Symmetrical'
  | 'Organic'
  | 'Parametric'
  | 'Mechanical'
  | 'Surface'
  | 'Solid';

export type ComplexityLevel = 'Very Low' | 'Low' | 'Medium' | 'High' | 'Very High';

export type RecommendedEngine = 'cadquery' | 'hunyuan3d' | 'blender';

/** Result of a pure local job inspection — no AI, no network. */
export interface JobInspection {
  modelType: ModelType;
  detectedCategory: string;
  geometry: GeometryType;
  recommendedEngine: RecommendedEngine;
  generationEngine: RecommendedEngine;
  cleanupEngine: 'None' | 'Blender';
  engineReason: string;
  expectedWorkflow: string[];
  expectedPipeline: string[];
  actualPipeline: string[];
  validationResult: string;
  failoverInfo: string;
  complexity: ComplexityLevel;
  expectedOutputs: string[];        // e.g. ['STL', 'STEP']
  confidence: number;               // 0–100
  selectedSkill: string;            // routed skill path, e.g. 'cadquery/generate_bracket.md'
}
