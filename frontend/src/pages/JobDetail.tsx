import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useApp } from '../hooks/useApp';
import { JobPanel } from '../components/JobPanel';
import { Loader2, AlertCircle, ArrowLeft } from 'lucide-react';
import { motion } from 'framer-motion';
import type { Job, JobStatus, OutputFile } from '../types';
import * as api from '../api/client';

export const JobDetail: React.FC = () => {
  const { jobId } = useParams<{ jobId: string }>();
  const { refreshJobs } = useApp();
  const navigate = useNavigate();

  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!jobId) return;
    setLoading(true);
    api.getJob(jobId)
      .then(setJob)
      .catch(e => setError(e instanceof Error ? e.message : 'Failed to load job'))
      .finally(() => setLoading(false));
  }, [jobId]);

  const handleStatusRefreshed = (status: JobStatus, outputs: OutputFile[]) => {
    if (!job) return;
    setJob(prev => prev ? { ...prev, status, outputFiles: outputs } : null);
    if (status === 'completed' || status === 'failed') {
      void refreshJobs();
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">
      <header className="h-16 border-b border-[#232733] bg-[#0d0f12]/50 backdrop-blur-md flex items-center px-6 gap-3 shrink-0">
        <button
          onClick={() => navigate('/')}
          className="text-gray-400 hover:text-white transition-colors"
        >
          <ArrowLeft size={16} />
        </button>
        <span className="text-xs font-mono text-gray-400">{jobId}</span>
      </header>

      <div className="flex-1 overflow-y-auto flex flex-col items-center justify-start p-6">
        {loading && (
          <div className="flex items-center gap-2 text-gray-400 mt-16">
            <Loader2 size={18} className="animate-spin" />
            <span className="text-sm">Loading job…</span>
          </div>
        )}

        {error && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center gap-3 p-4 rounded-xl bg-red-500/10 border border-red-500/25 max-w-lg w-full mt-8"
          >
            <AlertCircle size={16} className="text-red-400 shrink-0" />
            <span className="text-xs text-red-300">{error}</span>
          </motion.div>
        )}

        {!loading && !error && job && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="w-full"
          >
            <JobPanel job={job} onStatusRefreshed={handleStatusRefreshed} />
          </motion.div>
        )}
      </div>
    </div>
  );
};
