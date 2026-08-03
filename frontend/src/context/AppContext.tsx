import { useState, useEffect, useCallback } from 'react';
import type { Job, JobSummary, Settings } from '../types';
import { AppContext } from './AppContextObject';
import * as api from '../api/client';

// ─── localStorage keys (UI prefs only — NO job data) ─────────────────────────

const PREFS_KEY = 'stl_studio_prefs';

const DEFAULT_SETTINGS: Settings = {
  generationStrategy: 'automatic',
  defaultEngine: 'automatic',
  defaultQuality: 'balanced',
  preferredAi: 'codex',
  outputFolder: '',
  theme: 'dark',
};

function loadPrefsFromStorage(): Settings {
  try {
    const raw = localStorage.getItem(PREFS_KEY);
    if (raw) return { ...DEFAULT_SETTINGS, ...JSON.parse(raw) };
  } catch {
    // ignore corrupt storage
  }
  return DEFAULT_SETTINGS;
}

function savePrefsToStorage(settings: Settings): void {
  try {
    localStorage.setItem(PREFS_KEY, JSON.stringify(settings));
  } catch {
    // ignore storage errors
  }
}

// ─── Provider ────────────────────────────────────────────────────────────────

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [settings, setSettings] = useState<Settings>(loadPrefsFromStorage);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const [jobs, setJobs] = useState<JobSummary[]>([]);
  const [activeJob, setActiveJob] = useState<Job | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Apply theme to <html> element
  useEffect(() => {
    const root = document.documentElement;
    root.classList.remove('light', 'dark');
    if (settings.theme === 'system') {
      const sys = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
      root.classList.add(sys);
    } else {
      root.classList.add(settings.theme);
    }
  }, [settings.theme]);

  // Load jobs from backend on mount
  useEffect(() => {
    refreshJobs();
  }, []);

  // ─── Settings ──────────────────────────────────────────────────────────────

  const updateSettings = useCallback(async (partial: Partial<Settings>) => {
    const next = { ...settings, ...partial };
    setSettings(next);
    savePrefsToStorage(next);
    // Persist to backend
    try {
      await api.saveSettings(next);
    } catch (e) {
      console.warn('Failed to persist settings to backend:', e);
    }
  }, [settings]);

  // ─── Jobs ──────────────────────────────────────────────────────────────────

  const refreshJobs = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const list = await api.listJobs();
      setJobs(list);
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Failed to load jobs';
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const selectJob = useCallback(async (jobId: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const job = await api.getJob(jobId);
      setActiveJob(job);
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Failed to load job';
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const clearActiveJob = useCallback(() => {
    setActiveJob(null);
  }, []);

  const removeJob = useCallback(async (jobId: string) => {
    try {
      await api.deleteJob(jobId);
      setJobs(prev => prev.filter(j => j.id !== jobId));
      if (activeJob?.id === jobId) setActiveJob(null);
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Failed to delete job';
      setError(msg);
    }
  }, [activeJob]);

  return (
    <AppContext.Provider
      value={{
        settings,
        sidebarCollapsed,
        setSidebarCollapsed,
        updateSettings,
        jobs,
        activeJob,
        isLoading,
        error,
        refreshJobs,
        selectJob,
        clearActiveJob,
        removeJob,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};
