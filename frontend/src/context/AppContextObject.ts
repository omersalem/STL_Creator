import { createContext } from 'react';
import type { Job, JobSummary, Settings } from '../types';

export interface AppContextValue {
  // ─── UI State ─────────────────────────────────────────────────────────────
  settings: Settings;
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (v: boolean) => void;

  // ─── Settings ─────────────────────────────────────────────────────────────
  updateSettings: (partial: Partial<Settings>) => Promise<void>;

  // ─── Jobs (backend is source of truth) ───────────────────────────────────
  jobs: JobSummary[];
  activeJob: Job | null;
  isLoading: boolean;
  error: string | null;

  refreshJobs: () => Promise<void>;
  selectJob: (jobId: string) => Promise<void>;
  clearActiveJob: () => void;
  removeJob: (jobId: string) => Promise<void>;
}

export const AppContext = createContext<AppContextValue>({
  settings: {
    generationStrategy: 'automatic',
    defaultEngine: 'automatic',
    defaultQuality: 'balanced',
    preferredAi: 'codex',
    outputFolder: '',
    theme: 'dark',
  },
  sidebarCollapsed: false,
  setSidebarCollapsed: () => {},
  updateSettings: async () => {},
  jobs: [],
  activeJob: null,
  isLoading: false,
  error: null,
  refreshJobs: async () => {},
  selectJob: async () => {},
  clearActiveJob: () => {},
  removeJob: async () => {},
});
