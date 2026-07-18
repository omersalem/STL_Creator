import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../hooks/useApp';
import { FolderOpen, Trash2, RefreshCw, Clock, Cpu, Zap } from 'lucide-react';
import { motion } from 'framer-motion';
import type { JobStatus } from '../types';

function statusBadge(status: JobStatus) {
  const styles: Record<JobStatus, string> = {
    pending:   'bg-amber-500/15 text-amber-400 border-amber-500/25',
    running:   'bg-blue-500/15 text-blue-400 border-blue-500/25',
    completed: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/25',
    failed:    'bg-red-500/15 text-red-400 border-red-500/25',
    cancelled: 'bg-gray-500/15 text-gray-400 border-gray-500/25',
  };
  return `text-[10px] font-semibold px-2 py-0.5 rounded border ${styles[status]}`;
}

function formatDate(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleString(undefined, {
    month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
  });
}

export const History: React.FC = () => {
  const { jobs, refreshJobs, removeJob, selectJob, isLoading } = useApp();
  const navigate = useNavigate();
  const [deleting, setDeleting] = useState<string | null>(null);

  const handleOpen = async (jobId: string) => {
    await selectJob(jobId);
    navigate(`/job/${jobId}`);
  };

  const handleDelete = async (jobId: string) => {
    setDeleting(jobId);
    await removeJob(jobId);
    setDeleting(null);
  };

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">
      <header className="h-16 border-b border-[#232733] bg-[#0d0f12]/50 backdrop-blur-md flex items-center px-6 justify-between shrink-0">
        <div className="flex items-center gap-2">
          <h1 className="text-sm font-semibold text-white">History</h1>
          <span className="text-[10px] px-2 py-0.5 rounded bg-[#232733] text-gray-400 font-mono">
            {jobs.length} jobs
          </span>
        </div>
        <button
          onClick={refreshJobs}
          disabled={isLoading}
          className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white transition-colors disabled:opacity-40"
        >
          <RefreshCw size={13} className={isLoading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </header>

      <div className="flex-1 overflow-y-auto p-6">
        {jobs.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64 gap-3 text-center">
            <FolderOpen size={36} className="text-gray-700" />
            <p className="text-sm text-gray-500">No jobs yet.</p>
            <p className="text-xs text-gray-600">Create a job from the home screen to get started.</p>
          </div>
        ) : (
          <div className="flex flex-col gap-3 max-w-3xl mx-auto">
            {jobs.map((job, i) => (
              <motion.div
                key={job.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.04 }}
                className="group flex items-start gap-4 p-4 rounded-xl bg-[#111318] border border-[#232733]
                  hover:border-blue-500/30 transition-colors cursor-pointer"
                onClick={() => void handleOpen(job.id)}
              >
                <div className="flex flex-col gap-1.5 flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-xs font-mono text-gray-300">{job.id}</span>
                    <span className={statusBadge(job.status)}>{job.status}</span>
                    {job.outputCount > 0 && (
                      <span className="text-[10px] text-gray-500">{job.outputCount} file{job.outputCount !== 1 ? 's' : ''}</span>
                    )}
                  </div>
                  <p className="text-xs text-gray-400 leading-relaxed line-clamp-2">
                    {job.promptPreview}
                  </p>
                  <div className="flex items-center gap-3 text-[10px] text-gray-600 mt-0.5">
                    <span className="flex items-center gap-1">
                      <Clock size={10} />
                      {formatDate(job.createdAt)}
                    </span>
                    <span className="flex items-center gap-1">
                      <Cpu size={10} />
                      {job.engineMode}
                    </span>
                    <span className="flex items-center gap-1">
                      <Zap size={10} />
                      {job.quality}
                    </span>
                  </div>
                </div>

                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    void handleDelete(job.id);
                  }}
                  disabled={deleting === job.id}
                  className="opacity-0 group-hover:opacity-100 hover:text-red-500 p-1.5 rounded transition-all
                    text-gray-600 disabled:opacity-40 shrink-0"
                  title="Delete job"
                >
                  <Trash2 size={14} />
                </button>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
