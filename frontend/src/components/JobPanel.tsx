import { useState, useCallback, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  Copy, FolderOpen, RefreshCw, AlertCircle, Clock,
  Cpu, Zap, Download, Code, Terminal, FileText, BookOpen, ShieldCheck,
} from 'lucide-react';
import type { Job, JobStatus, OutputFile } from '../types';
import * as api from '../api/client';

// ─── Helpers ──────────────────────────────────────────────────────────────────

function statusColor(status: JobStatus): string {
  switch (status) {
    case 'completed': return 'text-emerald-400';
    case 'running':   return 'text-blue-400';
    case 'failed':    return 'text-red-400';
    case 'cancelled': return 'text-gray-400';
    default:          return 'text-amber-400'; // pending
  }
}

function statusLabel(status: JobStatus): string {
  switch (status) {
    case 'pending':   return 'Waiting for AI…';
    case 'running':   return 'AI is processing…';
    case 'completed': return 'Completed';
    case 'failed':    return 'Failed';
    case 'cancelled': return 'Cancelled';
  }
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`;
}

function engineBadge(engine: string): string {
  switch (engine) {
    case 'cadquery': return 'CadQuery';
    case 'blender':  return 'Blender';
    default:         return 'Auto';
  }
}

function qualityBadge(quality: string): string {
  switch (quality) {
    case 'fast':     return 'Fast';
    case 'accuracy': return 'Max Accuracy';
    default:         return 'Balanced';
  }
}

// ─── Props ────────────────────────────────────────────────────────────────────

interface JobPanelProps {
  job: Job;
  onStatusRefreshed: (status: JobStatus, outputs: OutputFile[]) => void;
}

// ─── Component ───────────────────────────────────────────────────────────────

export const JobPanel: React.FC<JobPanelProps> = ({ job, onStatusRefreshed }) => {
  const [status, setStatus] = useState<JobStatus>(job.status);
  const [outputs, setOutputs] = useState<OutputFile[]>(job.outputFiles);
  const [copied, setCopied] = useState(false);
  const [promptCopied, setPromptCopied] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [refreshError, setRefreshError] = useState<string | null>(null);

  // Tab state for Workspace inspection
  const [activeTab, setActiveTab] = useState<'details' | 'code' | 'log' | 'validation'>('details');
  const [codeContent, setCodeContent] = useState<string | null>(null);
  const [logContent, setLogContent] = useState<string | null>(null);
  const [validationContent, setValidationContent] = useState<string | null>(null);
  const [loadingFile, setLoadingFile] = useState(false);

  // Sync state with job prop changes
  useEffect(() => {
    setStatus(job.status);
    setOutputs(job.outputFiles);
    setCodeContent(null);
    setLogContent(null);
    setValidationContent(null);
    setActiveTab('details');
    setRefreshError(null);
  }, [job]);

  // ── Auto-Polling Status ─────────────────────────────────────────────────────
  useEffect(() => {
    if (status !== 'pending' && status !== 'running') return;

    let active = true;
    const interval = setInterval(async () => {
      try {
        const statusRes = await api.getJobStatus(job.id);
        const newStatus = statusRes.status;
        if (!active) return;

        if (newStatus !== status) {
          setStatus(newStatus);
          let newOutputs: OutputFile[] = [];
          if (newStatus === 'completed') {
            newOutputs = await api.getJobOutputs(job.id);
            setOutputs(newOutputs);
          }
          onStatusRefreshed(newStatus, newOutputs);
        }
      } catch (e) {
        console.warn('Failed to auto-poll status:', e);
      }
    }, 2000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [job.id, status, onStatusRefreshed]);

  // ── Copy AI Command ─────────────────────────────────────────────────────────
  const handleCopyCommand = useCallback(async () => {
    try {
      const { command } = await api.getAiCommand(job.id);
      await navigator.clipboard.writeText(command);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch (e) {
      console.error('Failed to copy command:', e);
    }
  }, [job.id]);

  // ── Copy Prompt Only ────────────────────────────────────────────────────────
  const handleCopyPrompt = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(job.prompt);
      setPromptCopied(true);
      setTimeout(() => setPromptCopied(false), 2000);
    } catch (e) {
      console.error('Failed to copy prompt:', e);
    }
  }, [job.prompt]);

  // ── Refresh Status (Manual) ─────────────────────────────────────────────────
  const handleRefresh = useCallback(async () => {
    setRefreshing(true);
    setRefreshError(null);
    try {
      const statusRes = await api.getJobStatus(job.id);
      const newStatus = statusRes.status;
      setStatus(newStatus);

      let newOutputs = outputs;
      if (newStatus === 'completed') {
        newOutputs = await api.getJobOutputs(job.id);
        setOutputs(newOutputs);
      }
      onStatusRefreshed(newStatus, newOutputs);
    } catch (e) {
      setRefreshError(e instanceof Error ? e.message : 'Failed to refresh status');
    } finally {
      setRefreshing(false);
    }
  }, [job.id, outputs, onStatusRefreshed]);

  // ── Open folder natively in OS explorer ────────────────────────────────────
  const handleOpenFolder = useCallback(async (subFolder?: string) => {
    try {
      await api.openJobFolder(job.id, subFolder);
    } catch (e) {
      console.warn('Native open failed, falling back to clipboard copy:', e);
      // Fallback: Copy path to clipboard
      const path = subFolder ? `${job.jobFolder}\\${subFolder}` : job.jobFolder;
      navigator.clipboard.writeText(path).catch(() => {});
    }
  }, [job.id, job.jobFolder]);

  // ── Fetch file content for viewer tabs ─────────────────────────────────────
  const loadTabFile = async (type: 'code' | 'log' | 'validation') => {
    setLoadingFile(true);
    try {
      const res = await api.getJobFile(job.id, type);
      if (type === 'code') setCodeContent(res.content);
      else if (type === 'log') setLogContent(res.content);
      else setValidationContent(res.content);
    } catch {
      if (type === 'code') setCodeContent('# No Python script generated by AI yet.');
      else if (type === 'log') setLogContent('No execution log found inside artifacts folder.');
      else setValidationContent('No validation report generated yet. Run the job first.');
    } finally {
      setLoadingFile(false);
    }
  };

  const handleTabChange = (tab: 'details' | 'code' | 'log' | 'validation') => {
    setActiveTab(tab);
    if (tab === 'code' && !codeContent) {
      loadTabFile('code');
    } else if (tab === 'log' && !logContent) {
      loadTabFile('log');
    } else if (tab === 'validation' && !validationContent) {
      loadTabFile('validation');
    }
  };

  const isCompleted = status === 'completed';
  const isFailed = status === 'failed';

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="w-full max-w-2xl mx-auto flex flex-col gap-4"
    >
      {/* ── Status Banner ───────────────────────────────────────────────────── */}
      <div className="flex items-center gap-3 p-4 rounded-xl bg-slate-900 border border-[#232733] shadow-md">
        <div className={`h-2.5 w-2.5 rounded-full ${status === 'running' ? 'bg-blue-500 animate-pulse' : statusColor(status)} shrink-0`} />
        <div className="flex flex-col gap-0.5 min-w-0">
          <span className="text-xs font-semibold text-white font-mono truncate">{job.id}</span>
          <span className="text-[10px] text-gray-500">Prepared on Local Workspace</span>
        </div>
        <span className={`ml-auto text-xs font-semibold ${statusColor(status)}`}>
          {statusLabel(status)}
        </span>
      </div>

      {/* ── Metadata Row ───────────────────────────────────────────────────── */}
      <div className="grid grid-cols-3 gap-3">
        {[
          { icon: Cpu, label: 'Engine', value: engineBadge(job.engineMode) },
          { icon: Zap, label: 'Quality', value: qualityBadge(job.quality) },
          { icon: Clock, label: 'AI Target', value: job.preferredAi === 'antigravity' ? 'Antigravity' : 'Codex' },
        ].map(({ icon: Icon, label, value }) => (
          <div
            key={label}
            className="flex flex-col gap-1 p-3 rounded-lg bg-[#161920] border border-[#232733]"
          >
            <span className="text-[10px] text-gray-500 uppercase tracking-wider flex items-center gap-1">
              <Icon size={10} />
              {label}
            </span>
            <span className="text-xs font-semibold text-white">{value}</span>
          </div>
        ))}
      </div>

      {/* ── Action Buttons ─────────────────────────────────────────────────── */}
      <div className="flex flex-col gap-3">
        {/* Row 1: Copy commands */}
        <div className="grid grid-cols-2 gap-3">
          <button
            id="btn-copy-ai-command"
            onClick={handleCopyCommand}
            className="flex items-center justify-center gap-2 px-4 py-3 rounded-xl
              bg-blue-600 hover:bg-blue-500 active:scale-[0.98] transition-all
              text-sm font-semibold text-white shadow-lg cursor-pointer select-none"
          >
            <Copy size={14} />
            {copied ? 'Command Copied!' : 'Copy AI Command'}
          </button>
          
          <button
            id="btn-copy-prompt-only"
            onClick={handleCopyPrompt}
            className="flex items-center justify-center gap-2 px-4 py-3 rounded-xl
              bg-[#161920] border border-[#232733] hover:border-blue-500/40
              hover:bg-[#1e2130] active:scale-[0.98] transition-all
              text-sm font-semibold text-gray-300 cursor-pointer select-none"
          >
            <Copy size={14} />
            {promptCopied ? 'Prompt Copied!' : 'Copy Prompt Only'}
          </button>
        </div>

        {/* Row 2: Native OS Folder Open Actions */}
        <div className="grid grid-cols-3 gap-2.5">
          <button
            id="btn-open-workspace"
            onClick={() => handleOpenFolder()}
            className="flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-lg
              bg-[#161920] border border-[#232733] hover:border-blue-500/40
              hover:bg-[#1e2130] active:scale-[0.98] transition-all
              text-xs font-medium text-gray-300 cursor-pointer select-none"
            title="Open job folder in File Explorer"
          >
            <FolderOpen size={13} />
            Open Folder
          </button>

          <button
            id="btn-open-outputs"
            onClick={() => handleOpenFolder('output')}
            className="flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-lg
              bg-[#161920] border border-[#232733] hover:border-blue-500/40
              hover:bg-[#1e2130] active:scale-[0.98] transition-all
              text-xs font-medium text-gray-300 cursor-pointer select-none"
            title="Open output folder in File Explorer"
          >
            <FolderOpen size={13} />
            Outputs
          </button>

          <button
            id="btn-open-artifacts"
            onClick={() => handleOpenFolder('artifacts')}
            className="flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-lg
              bg-[#161920] border border-[#232733] hover:border-blue-500/40
              hover:bg-[#1e2130] active:scale-[0.98] transition-all
              text-xs font-medium text-gray-300 cursor-pointer select-none"
            title="Open artifacts folder in File Explorer"
          >
            <FolderOpen size={13} />
            Artifacts
          </button>
        </div>
      </div>

      {/* ── Workspace Inspection Tabs ─────────────────────────────────────── */}
      <div className="w-full flex flex-col rounded-xl bg-[#111318] border border-[#232733] overflow-hidden">
        <div className="flex border-b border-[#232733] bg-[#0d0f12]/40">
          {[
            { id: 'details', label: 'Job Details', icon: FileText },
            { id: 'code', label: 'Generated Python', icon: Code },
            { id: 'log', label: 'Execution Log', icon: Terminal },
            { id: 'validation', label: 'Engineering Validation', icon: ShieldCheck },
          ].map(tab => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => handleTabChange(tab.id as any)}
                className={`flex-1 flex items-center justify-center gap-1.5 py-3 text-[11px] font-medium border-b-2 transition-all cursor-pointer ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-white bg-[#161920]/40'
                    : 'border-transparent text-gray-500 hover:text-gray-300'
                }`}
              >
                <Icon size={12} />
                {tab.label}
              </button>
            );
          })}
        </div>

        <div className="p-4 overflow-y-auto max-h-[350px] min-h-[160px] bg-[#111318]/60">
          {activeTab === 'details' && (
            <div className="flex flex-col gap-4">
              <div>
                <span className="text-[10px] text-gray-500 uppercase tracking-wider font-bold">Prompt</span>
                <p className="mt-1 text-xs text-gray-200 leading-relaxed whitespace-pre-wrap">
                  {job.prompt}
                </p>
              </div>
              {job.additionalInstructions && (
                <div>
                  <span className="text-[10px] text-gray-500 uppercase tracking-wider font-bold">
                    Additional Instructions
                  </span>
                  <p className="mt-1 text-xs text-gray-400 leading-relaxed whitespace-pre-wrap">
                    {job.additionalInstructions}
                  </p>
                </div>
              )}

              {/* Skill row */}
              {job.selectedSkill && (
                <div className="flex items-start gap-2 px-3 py-2.5 rounded-lg bg-[#0d0f12] border border-[#1e2128]">
                  <BookOpen size={13} className="text-blue-400 shrink-0 mt-0.5" />
                  <div className="flex flex-col gap-0.5 min-w-0">
                    <span className="text-[10px] text-gray-500 uppercase tracking-wider font-bold">Selected Skill</span>
                    <span className="text-[11px] font-semibold text-white">
                      {job.selectedSkill.split('/').pop()?.replace('.md', '').replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
                    </span>
                    <span className="text-[9px] font-mono text-gray-600 break-all">skills/{job.selectedSkill}</span>
                  </div>
                </div>
              )}
              <div className="grid grid-cols-2 gap-4 border-t border-[#232733]/50 pt-3">
                <div>
                  <span className="text-[10px] text-gray-500 uppercase tracking-wider font-bold">Workspace Path</span>
                  <p className="mt-0.5 text-[10px] font-mono text-gray-500 break-all">{job.jobFolder}</p>
                </div>
                <div>
                  <span className="text-[10px] text-gray-500 uppercase tracking-wider font-bold">Expected Deliverables</span>
                  <div className="mt-1 flex gap-1 flex-wrap">
                    {job.expectedOutputs.map(o => (
                      <span
                        key={o}
                        className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-[#1a1f2e] border border-[#2a3050] text-blue-300"
                      >
                        {o}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'code' && (
            <div className="font-mono text-[11px] text-gray-300 whitespace-pre leading-relaxed select-text overflow-x-auto">
              {loadingFile ? (
                <div className="text-gray-500 italic flex items-center gap-2">
                  <RefreshCw size={12} className="animate-spin" />
                  Loading script content...
                </div>
              ) : (
                codeContent || <span className="text-gray-500 italic">No python script has been generated inside artifacts/ yet.</span>
              )}
            </div>
          )}

          {activeTab === 'log' && (
            <div className="font-mono text-[11px] text-gray-400 whitespace-pre leading-relaxed select-text overflow-x-auto">
              {loadingFile ? (
                <div className="text-gray-500 italic flex items-center gap-2">
                  <RefreshCw size={12} className="animate-spin" />
                  Loading execution logs...
                </div>
              ) : (
                logContent || <span className="text-gray-500 italic">No execution logs found inside artifacts/ yet.</span>
              )}
            </div>
          )}

          {activeTab === 'validation' && (
            <div className="text-[12px] text-gray-300 select-text overflow-x-auto leading-relaxed max-w-full prose prose-invert">
              {loadingFile ? (
                <div className="text-gray-500 italic flex items-center gap-2 font-mono">
                  <RefreshCw size={12} className="animate-spin" />
                  Running STL validation diagnostics...
                </div>
              ) : (
                validationContent ? (
                  <div className="whitespace-pre-wrap font-mono whitespace-pre text-gray-300">
                    {validationContent}
                  </div>
                ) : (
                  <span className="text-gray-500 italic">No validation report generated yet. Run the job first.</span>
                )
              )}
            </div>
          )}
        </div>
      </div>

      {/* ── Error Banner ───────────────────────────────────────────────────── */}
      {(refreshError || isFailed) && (
        <div className="flex items-start gap-3 p-4 rounded-xl bg-red-500/10 border border-red-500/25">
          <AlertCircle className="text-red-400 shrink-0 mt-0.5" size={16} />
          <div className="text-xs text-red-300 leading-relaxed">
            {isFailed
              ? 'The AI reported a failure. Check artifacts/execution.log inside the job folder for details.'
              : refreshError}
          </div>
        </div>
      )}

      {/* ── Output Files (visible when completed) ─────────────────────────── */}
      {isCompleted && outputs.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-col gap-2"
        >
          <span className="text-[10px] text-gray-500 uppercase tracking-wider px-1 font-bold">
            Generated CAD Files
          </span>
          {outputs.map(file => (
            <div
              key={file.path}
              className="flex items-center gap-3 p-3 rounded-lg bg-[#161920] border border-[#232733]
                hover:border-emerald-500/30 transition-colors"
            >
              <span className="text-[10px] font-mono font-bold px-2 py-1 rounded
                bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 uppercase">
                {file.extension}
              </span>
              <div className="flex flex-col min-w-0 flex-1">
                <span className="text-xs font-semibold text-white truncate">{file.name}</span>
                <span className="text-[10px] text-gray-500">{formatBytes(file.sizeBytes)}</span>
              </div>
              <a
                href={`http://localhost:8000/static/jobs/${job.id}/output/${file.name}`}
                download={file.name}
                className="flex items-center gap-1 text-[10px] font-semibold text-blue-400
                  hover:text-blue-300 transition-colors cursor-pointer"
              >
                <Download size={12} />
                Download
              </a>
            </div>
          ))}
        </motion.div>
      )}

      {/* ── Waiting Hint ───────────────────────────────────────────────────── */}
      {status === 'pending' && (
        <div className="flex items-center justify-between p-3.5 rounded-xl bg-blue-500/5 border border-blue-500/15">
          <p className="text-[11px] text-gray-400 leading-relaxed max-w-[80%]">
            Copy the AI Command above and paste it into{' '}
            <span className="text-white font-semibold">
              {job.preferredAi === 'antigravity' ? 'Antigravity Desktop' : 'Codex Desktop'}
            </span>
            . The app will auto-detect changes when the AI starts writing to the job workspace.
          </p>
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="flex items-center gap-1 text-[10px] font-semibold text-blue-400 hover:text-blue-300 transition-colors cursor-pointer bg-blue-500/10 px-2.5 py-1.5 rounded"
          >
            <RefreshCw size={10} className={refreshing ? 'animate-spin' : ''} />
            Force Sync
          </button>
        </div>
      )}
    </motion.div>
  );
};
