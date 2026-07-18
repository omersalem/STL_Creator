import { useState } from 'react';
import { useApp } from '../hooks/useApp';
import { EngineSelector } from '../components/EngineSelector';
import { QualitySelector } from '../components/QualitySelector';
import { InputArea } from '../components/InputArea';
import { JobPanel } from '../components/JobPanel';
import { JobInspector } from '../components/JobInspector';
import { inspectJob } from '../hooks/useJobInspector';
import type { EngineType, Job, JobInspection, JobStatus, OutputFile, QualityType } from '../types';
import { Box, ArrowRight, Bot } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import * as api from '../api/client';

// ─── Quick start suggestions ─────────────────────────────────────────────────

const SUGGESTIONS = [
  {
    title: 'Mechanical Bracket',
    desc: 'Parameterized base plate with 4 screw holes.',
    prompt:
      'Create a flat parametric bracket, width 90mm, height 45mm, thickness 6mm, '
      + 'with 4 mounting holes at corners diameter 5mm.',
    engine: 'cadquery' as const,
  },
  {
    title: 'Geometric Vase',
    desc: 'Organic twisted cylinder with a hex profile.',
    prompt:
      'Design an elegant organic twisted vase with a hexagonal base and a flared neck, height 120mm.',
    engine: 'blender' as const,
  },
  {
    title: 'Custom Enclosure',
    desc: 'Wall-mounted electronics case shell.',
    prompt:
      'Generate an open rectangular electronics casing enclosure, length 110mm, width 70mm, '
      + 'wall thickness 3mm, with mounting tabs.',
    engine: 'cadquery' as const,
  },
];

// ─── Pending job data captured before inspector shows ─────────────────────────

interface PendingJob {
  text: string;
  additionalInstructions: string;
  image?: string;
  selectedSkill?: string;
}

// ─── Component ───────────────────────────────────────────────────────────────

export const Home: React.FC = () => {
  const { settings, refreshJobs, updateSettings } = useApp();

  const [engine, setEngine] = useState<EngineType>(settings.defaultEngine);
  const [quality, setQuality] = useState<QualityType>(settings.defaultQuality);

  const [activeJob, setActiveJob] = useState<Job | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  // ── Inspector state ───────────────────────────────────────────────────────
  const [pendingJob, setPendingJob] = useState<PendingJob | null>(null);
  const [inspection, setInspection] = useState<JobInspection | null>(null);

  // ── Intercept InputArea submit — show inspector first ─────────────────────
  const handlePreGenerate = (text: string, additionalInstructions: string, image?: string) => {
    if (!text.trim() && !image) return;
    const result = inspectJob(text, additionalInstructions, engine, quality);
    setPendingJob({ text, additionalInstructions, image });
    setInspection(result);
  };

  // ── Actually create the job (called after inspector Continue) ─────────────
  const commitJob = async (pending: PendingJob) => {
    setIsCreating(true);
    setCreateError(null);
    try {
      const job = await api.createJob({
        prompt: pending.text,
        additionalInstructions: pending.additionalInstructions,
        engineMode: engine,
        quality,
        preferredAi: settings.preferredAi,
        imageBase64: pending.image,
        selectedSkill: pending.selectedSkill,
      });
      setActiveJob(job);
      await refreshJobs();
    } catch (e) {
      setCreateError(e instanceof Error ? e.message : 'Failed to create job');
    } finally {
      setIsCreating(false);
    }
  };

  // ── Inspector actions ─────────────────────────────────────────────────────
  const handleInspectorContinue = (skillPath: string) => {
    if (!pendingJob) return;
    const captured = { ...pendingJob, selectedSkill: skillPath };
    setPendingJob(null);
    setInspection(null);
    void commitJob(captured);
  };

  const handleInspectorEdit = () => {
    // Close inspector — InputArea keeps its state via controlled parent
    setInspection(null);
    // Keep pendingJob so caller can restore — InputArea is uncontrolled,
    // so we simply dismiss and let the user edit again.
    setPendingJob(null);
  };

  const handleInspectorCancel = () => {
    setPendingJob(null);
    setInspection(null);
  };

  // ── Handle status refresh from JobPanel ───────────────────────────────────
  const handleStatusRefreshed = (status: JobStatus, outputs: OutputFile[]) => {
    if (!activeJob) return;
    setActiveJob(prev => prev ? { ...prev, status, outputFiles: outputs } : null);
    if (status === 'completed' || status === 'failed') {
      refreshJobs();
    }
  };

  // ── Start a new job ───────────────────────────────────────────────────────
  const handleNewJob = () => {
    setActiveJob(null);
    setCreateError(null);
  };

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">
      {/* ── Inspector overlay (rendered at root so it's above everything) ── */}
      {inspection && pendingJob && (
        <JobInspector
          inspection={inspection}
          prompt={pendingJob.text}
          onContinue={handleInspectorContinue}
          onEdit={handleInspectorEdit}
          onCancel={handleInspectorCancel}
        />
      )}

      {/* ── Top bar ───────────────────────────────────────────────────────── */}
      <header className="h-16 border-b border-[#232733] bg-[#0d0f12]/50 backdrop-blur-md flex items-center px-6 justify-between shrink-0">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
            Active Workspace
          </span>
          <span className="text-xs text-white bg-[#161920] px-2.5 py-1 rounded-md border border-[#232733] font-mono">
            {activeJob ? activeJob.id : 'New Job'}
          </span>
        </div>
        <div className="flex items-center gap-4">
          <button
            onClick={() => updateSettings({ preferredAi: settings.preferredAi === 'codex' ? 'antigravity' : 'codex' })}
            className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white transition-colors px-2.5 py-1.5 rounded-lg border border-[#232733] bg-[#161920]/40 hover:bg-[#161920] cursor-pointer"
            title="Click to toggle Preferred AI Desktop"
          >
            <Bot size={13} className="text-blue-400" />
            <span>AI: <span className="font-semibold text-white capitalize">{settings.preferredAi}</span></span>
          </button>

          <div className="flex items-center gap-2">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
            <span className="text-xs text-gray-400">Local — No Cloud</span>
          </div>
        </div>
      </header>

      {/* ── Main content ──────────────────────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto flex flex-col">
        <AnimatePresence mode="wait">
          {activeJob ? (
            /* ── Job Panel ───────────────────────────────────────────────── */
            <motion.div
              key="job-panel"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="flex-1 flex flex-col items-center justify-start p-6 gap-4"
            >
              <JobPanel job={activeJob} onStatusRefreshed={handleStatusRefreshed} />
              <button
                id="btn-new-job"
                onClick={handleNewJob}
                className="text-xs text-gray-500 hover:text-gray-300 transition-colors underline underline-offset-4"
              >
                ← Prepare a new Job
              </button>
            </motion.div>
          ) : (
            /* ── Welcome Panel ───────────────────────────────────────────── */
            <motion.div
              key="welcome"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="flex-1 flex flex-col items-center justify-center p-6 w-full max-w-2xl mx-auto gap-8"
            >
              {/* Hero */}
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="text-center flex flex-col items-center gap-3"
              >
                <div className="p-3.5 rounded-2xl bg-blue-600/10 border border-blue-500/20 text-blue-500 shadow-md">
                  <Box size={36} />
                </div>
                <h1 className="text-2xl font-bold tracking-tight text-white mt-1">AI STL Studio</h1>
                <p className="text-xs text-gray-400 max-w-sm leading-relaxed">
                  Prepare professional 3D engineering jobs. Let Codex or Antigravity Desktop
                  execute them with CadQuery or Blender.
                </p>
              </motion.div>

              {/* Engine + Quality selectors */}
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.1 }}
                className="w-full grid grid-cols-2 gap-4 p-4 rounded-xl bg-[#161920] border border-[#232733]"
              >
                <EngineSelector selected={engine} onChange={setEngine} />
                <QualitySelector selected={quality} onChange={setQuality} />
              </motion.div>

              {/* Quick-start cards */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.2 }}
                className="w-full flex flex-col gap-2.5"
              >
                <div className="text-[10px] font-semibold text-gray-500 tracking-wider uppercase px-1">
                  Quick Start Templates
                </div>
                <div className="grid grid-cols-3 gap-3">
                  {SUGGESTIONS.map((sug, i) => (
                    <button
                      key={i}
                      onClick={() => {
                        setEngine(sug.engine);
                        handlePreGenerate(sug.prompt, '');
                      }}
                      disabled={isCreating}
                      className="p-3 rounded-lg bg-[#111318] border border-[#232733]
                        hover:border-blue-500/30 text-left hover:bg-[#161920]/40 transition-all
                        cursor-pointer flex flex-col justify-between group h-28
                        disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <div className="flex flex-col gap-1">
                        <span className="text-xs font-semibold text-white group-hover:text-blue-400 transition-colors">
                          {sug.title}
                        </span>
                        <span className="text-[10px] text-gray-500 leading-normal line-clamp-2">
                          {sug.desc}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-[9px] text-gray-600 group-hover:text-gray-400 transition-colors uppercase font-semibold">
                        <span>Use Template</span>
                        <ArrowRight size={10} />
                      </div>
                    </button>
                  ))}
                </div>
              </motion.div>

              {/* Create error */}
              {createError && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="w-full p-3 rounded-lg bg-red-500/10 border border-red-500/25 text-xs text-red-300"
                >
                  {createError}
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        {/* ── Input bar ─────────────────────────────────────────────────────── */}
        {!activeJob && (
          <div className="p-4 border-t border-[#232733] bg-[#0d0f12]/50 backdrop-blur-md shrink-0">
            <InputArea
              onGenerate={handlePreGenerate}
              disabled={isCreating}
            />
            {isCreating && (
              <p className="text-[11px] text-center text-gray-500 mt-2">
                Creating job folder…
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
