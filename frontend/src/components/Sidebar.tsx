import { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useApp } from '../hooks/useApp';
import {
  Plus,
  History as HistoryIcon,
  FolderDown,
  Settings as SettingsIcon,
  ChevronLeft,
  ChevronRight,
  FolderOpen,
  Trash2,
  Cpu,
  RefreshCw,
  Search,
  Bot,
} from 'lucide-react';
import { motion } from 'framer-motion';
import type { JobStatus } from '../types';

function statusDot(status: JobStatus): string {
  switch (status) {
    case 'completed': return 'bg-emerald-500';
    case 'running':   return 'bg-blue-500 animate-pulse';
    case 'failed':    return 'bg-red-500';
    default:          return 'bg-amber-400';
  }
}

export const Sidebar: React.FC = () => {
  const {
    jobs,
    sidebarCollapsed,
    setSidebarCollapsed,
    selectJob,
    removeJob,
    refreshJobs,
    isLoading,
    settings,
    updateSettings,
  } = useApp();

  const [search, setSearch] = useState('');

  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  const handleNewJob = () => {
    navigate('/');
  };

  const handleSelectJob = async (jobId: string) => {
    await selectJob(jobId);
    navigate(`/job/${jobId}`);
  };

  return (
    <motion.div
      animate={{ width: sidebarCollapsed ? 64 : 260 }}
      transition={{ duration: 0.2, ease: 'easeInOut' }}
      className="h-screen bg-[#111318] border-r border-[#232733] flex flex-col relative shrink-0"
      aria-label="Sidebar navigation"
    >
      {/* Header / Logo */}
      <div className="h-16 border-b border-[#232733] flex items-center px-3.5 justify-between overflow-hidden">
        {!sidebarCollapsed && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center justify-between w-full gap-2"
          >
            <div className="flex items-center gap-1.5 min-w-0">
              <div className="p-1 rounded-lg bg-blue-500/10 text-blue-500 border border-blue-500/20 shrink-0">
                <Cpu size={16} className="animate-pulse" />
              </div>
              <span className="font-semibold text-xs tracking-wider text-white truncate uppercase">AI STL Studio</span>
            </div>
            <button
              onClick={() => updateSettings({ preferredAi: settings.preferredAi === 'codex' ? 'antigravity' : 'codex' })}
              className="text-[9px] px-1.5 py-0.5 rounded border border-[#232733] bg-[#161920] hover:bg-blue-500/10 hover:border-blue-500/30 text-gray-400 hover:text-blue-400 transition-all cursor-pointer font-bold flex items-center gap-0.5 shrink-0"
              title="Click to toggle Preferred AI Desktop"
            >
              <Bot size={9} />
              {settings.preferredAi === 'codex' ? 'Codex' : 'Antigravity'}
            </button>
          </motion.div>
        )}
        {sidebarCollapsed && (
          <div className="mx-auto p-1.5 rounded-lg bg-blue-500/10 text-blue-500 border border-blue-500/20">
            <Cpu size={18} />
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="p-3 flex flex-col gap-2">
        <button
          id="btn-new-job"
          onClick={handleNewJob}
          className="flex items-center gap-2 py-2 px-3 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-medium text-sm transition-all shadow-md active:scale-[0.98] w-full justify-center"
          title="New Job"
        >
          <Plus size={16} />
          {!sidebarCollapsed && <span>New Job</span>}
        </button>
      </div>

      {/* Navigation Links */}
      <nav className="px-2 py-1 flex flex-col gap-1" aria-label="Main Navigation">
        <button
          onClick={() => navigate('/history')}
          className={`flex items-center gap-3 py-2 px-3 rounded-lg text-sm transition-colors text-left w-full ${
            isActive('/history')
              ? 'bg-[#232733] text-white font-medium'
              : 'text-gray-400 hover:text-white hover:bg-[#1a1d24]'
          }`}
          title="History"
        >
          <HistoryIcon size={16} />
          {!sidebarCollapsed && <span>History</span>}
        </button>

        <button
          onClick={() => navigate('/generated-files')}
          className={`flex items-center gap-3 py-2 px-3 rounded-lg text-sm transition-colors text-left w-full ${
            isActive('/generated-files')
              ? 'bg-[#232733] text-white font-medium'
              : 'text-gray-400 hover:text-white hover:bg-[#1a1d24]'
          }`}
          title="Generated Files"
        >
          <FolderDown size={16} />
          {!sidebarCollapsed && <span>Generated Files</span>}
        </button>

        <button
          onClick={() => navigate('/settings')}
          className={`flex items-center gap-3 py-2 px-3 rounded-lg text-sm transition-colors text-left w-full ${
            isActive('/settings')
              ? 'bg-[#232733] text-white font-medium'
              : 'text-gray-400 hover:text-white hover:bg-[#1a1d24]'
          }`}
          title="Settings"
        >
          <SettingsIcon size={16} />
          {!sidebarCollapsed && <span>Settings</span>}
        </button>
      </nav>

      {/* Divider */}
      <div className="h-[1px] bg-[#232733] my-2 mx-3" />

      {/* Recent Jobs List */}
      {!sidebarCollapsed && (
        <div className="flex-1 overflow-y-auto px-2 pb-4 flex flex-col min-h-0">
          <div className="flex items-center justify-between px-3 mb-2 shrink-0">
            <span className="text-[10px] text-gray-500 font-semibold tracking-wider uppercase">
              Recent Jobs
            </span>
            <button
              onClick={refreshJobs}
              disabled={isLoading}
              className="text-gray-600 hover:text-gray-400 transition-colors disabled:opacity-40"
              title="Refresh jobs"
            >
              <RefreshCw size={11} className={isLoading ? 'animate-spin' : ''} />
            </button>
          </div>

          {/* Search Box */}
          <div className="px-1.5 mb-2 relative shrink-0">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search jobs..."
              className="w-full bg-[#161920] border border-[#232733] rounded-lg pl-7 pr-7 py-1.5 text-[11px] text-white placeholder-gray-600 outline-none focus:border-blue-500/50"
            />
            <Search className="absolute left-4 top-2.5 text-gray-600" size={11} />
            {search && (
              <button
                onClick={() => setSearch('')}
                className="absolute right-4 top-2 text-[10px] text-gray-500 hover:text-gray-300 font-bold"
              >
                ×
              </button>
            )}
          </div>

          <div className="flex-1 overflow-y-auto flex flex-col gap-0.5 min-h-0">
            {jobs.length === 0 ? (
              <div className="text-xs text-gray-600 px-3 py-2 italic">
                No jobs yet
              </div>
            ) : (() => {
              const filtered = jobs.filter(j =>
                j.id.toLowerCase().includes(search.toLowerCase()) ||
                j.promptPreview.toLowerCase().includes(search.toLowerCase())
              );
              
              if (filtered.length === 0) {
                return (
                  <div className="text-xs text-gray-600 px-3 py-2 italic">
                    No matching jobs
                  </div>
                );
              }

              const displayJobs = search ? filtered : filtered.slice(0, 10);

              return (
                <>
                  {displayJobs.map(job => (
                    <div
                      key={job.id}
                      className="group flex items-center justify-between rounded-lg px-3 py-1.5 text-xs
                        transition-colors cursor-pointer text-gray-400 hover:bg-[#15181e] hover:text-white"
                      onClick={() => void handleSelectJob(job.id)}
                    >
                      <div className="flex items-center gap-2 overflow-hidden flex-1 min-w-0">
                        <span className={`h-1.5 w-1.5 rounded-full shrink-0 ${statusDot(job.status)}`} />
                        <FolderOpen size={11} className="shrink-0 text-gray-600" />
                        <span className="truncate font-mono text-[11px]">{job.id}</span>
                      </div>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          void removeJob(job.id);
                        }}
                        className="opacity-0 group-hover:opacity-100 hover:text-red-500 p-0.5 rounded transition-opacity ml-1 shrink-0"
                        title="Delete job"
                      >
                        <Trash2 size={11} />
                      </button>
                    </div>
                  ))}
                  {!search && filtered.length > 10 && (
                    <button
                      onClick={() => navigate('/history')}
                      className="text-[10px] text-blue-500 hover:text-blue-400 hover:underline text-center mt-2 cursor-pointer font-medium py-1"
                    >
                      View all {filtered.length} jobs
                    </button>
                  )}
                </>
              );
            })()}
          </div>
        </div>
      )}

      {/* Collapse Toggle */}
      <button
        onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
        className="absolute -right-3 top-1/2 -translate-y-1/2 w-6 h-6 rounded-full border border-[#232733] bg-[#111318] hover:bg-[#1a1d24] text-gray-400 hover:text-white flex items-center justify-center cursor-pointer shadow-md z-20"
        aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
      >
        {sidebarCollapsed ? <ChevronRight size={12} /> : <ChevronLeft size={12} />}
      </button>
    </motion.div>
  );
};
