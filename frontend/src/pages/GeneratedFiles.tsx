import { useState, useEffect } from 'react';
import { Download, FolderDown, RefreshCw, AlertCircle } from 'lucide-react';
import { motion } from 'framer-motion';
import * as api from '../api/client';
import type { OutputFile } from '../types';

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`;
}

const EXT_COLORS: Record<string, string> = {
  stl:  'text-blue-400 border-blue-500/20 bg-blue-500/10',
  step: 'text-violet-400 border-violet-500/20 bg-violet-500/10',
  obj:  'text-amber-400 border-amber-500/20 bg-amber-500/10',
  blend:'text-orange-400 border-orange-500/20 bg-orange-500/10',
  py:   'text-emerald-400 border-emerald-500/20 bg-emerald-500/10',
  png:  'text-pink-400 border-pink-500/20 bg-pink-500/10',
};

function extStyle(ext: string): string {
  return EXT_COLORS[ext.toLowerCase()] ?? 'text-gray-400 border-gray-500/20 bg-gray-500/10';
}

export const GeneratedFiles: React.FC = () => {
  const [files, setFiles] = useState<OutputFile[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await api.fetchGeneratedFiles();
      setFiles(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load generated files');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  // Build download URL from static mount
  const downloadUrl = (file: OutputFile): string => {
    // Extract job ID from path, e.g. ...jobs/job_20240715_161000/output/model.stl
    const parts = file.path.replace(/\\/g, '/').split('/');
    const jobIdx = parts.findIndex(p => p.startsWith('job_'));
    if (jobIdx >= 0) {
      const jobId = parts[jobIdx];
      return `http://localhost:8000/static/jobs/${jobId}/output/${file.name}`;
    }
    return `http://localhost:8000/static/output/${file.name}`;
  };

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">
      <header className="h-16 border-b border-[#232733] bg-[#0d0f12]/50 backdrop-blur-md flex items-center px-6 justify-between shrink-0">
        <div className="flex items-center gap-2">
          <h1 className="text-sm font-semibold text-white">Generated Files</h1>
          {!loading && (
            <span className="text-[10px] px-2 py-0.5 rounded bg-[#232733] text-gray-400 font-mono">
              {files.length} file{files.length !== 1 ? 's' : ''}
            </span>
          )}
        </div>
        <button
          onClick={load}
          disabled={loading}
          className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white transition-colors disabled:opacity-40"
        >
          <RefreshCw size={13} className={loading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </header>

      <div className="flex-1 overflow-y-auto p-6">
        {error && (
          <div className="flex items-center gap-3 p-4 mb-4 rounded-xl bg-red-500/10 border border-red-500/25">
            <AlertCircle size={16} className="text-red-400 shrink-0" />
            <span className="text-xs text-red-300">{error}</span>
          </div>
        )}

        {!loading && files.length === 0 && !error && (
          <div className="flex flex-col items-center justify-center h-64 gap-3 text-center">
            <FolderDown size={36} className="text-gray-700" />
            <p className="text-sm text-gray-500">No generated files yet.</p>
            <p className="text-xs text-gray-600">
              Completed jobs will have their output files listed here.
            </p>
          </div>
        )}

        {files.length > 0 && (
          <div className="flex flex-col gap-2 max-w-3xl mx-auto">
            {files.map((file, i) => (
              <motion.div
                key={file.path}
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
                className="flex items-center gap-4 p-4 rounded-xl bg-[#111318] border border-[#232733]
                  hover:border-blue-500/25 transition-colors"
              >
                <span className={`text-[10px] font-mono font-bold px-2 py-1 rounded border uppercase ${extStyle(file.extension)}`}>
                  {file.extension}
                </span>

                <div className="flex flex-col min-w-0 flex-1">
                  <span className="text-xs font-semibold text-white truncate">{file.name}</span>
                  <span className="text-[10px] text-gray-500 font-mono truncate">{file.path}</span>
                </div>

                <div className="flex items-center gap-4 shrink-0">
                  <span className="text-[10px] text-gray-500">{formatBytes(file.sizeBytes)}</span>
                  <a
                    href={downloadUrl(file)}
                    download={file.name}
                    className="flex items-center gap-1 text-xs font-semibold text-blue-400
                      hover:text-blue-300 transition-colors px-3 py-1.5 rounded-lg border
                      border-blue-500/20 bg-blue-500/10 hover:bg-blue-500/20"
                  >
                    <Download size={12} />
                    Download
                  </a>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
