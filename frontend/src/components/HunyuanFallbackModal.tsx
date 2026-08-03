import React from 'react';
import { AlertTriangle, RefreshCw, FileText, Settings, ShieldAlert, XCircle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface HunyuanFallbackModalProps {
  isOpen: boolean;
  reason?: string;
  onRetry: () => void;
  onOpenLogs: () => void;
  onOpenConfig: () => void;
  onUseBlender: () => void;
  onCancel: () => void;
}

export const HunyuanFallbackModal: React.FC<HunyuanFallbackModalProps> = ({
  isOpen,
  reason = 'Hunyuan3D API unreachable after startup command and timeout polling.',
  onRetry,
  onOpenLogs,
  onOpenConfig,
  onUseBlender,
  onCancel,
}) => {
  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="w-full max-w-md bg-[#161920] border border-amber-500/30 rounded-2xl p-6 shadow-2xl flex flex-col gap-5 text-gray-200"
        >
          {/* Header */}
          <div className="flex items-start gap-3 border-b border-[#2a2f3d] pb-4">
            <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-400">
              <AlertTriangle size={22} />
            </div>
            <div className="flex flex-col gap-1">
              <h2 className="text-sm font-bold text-white">Hunyuan3D Could Not Be Started</h2>
              <p className="text-[11px] text-gray-400 leading-snug">{reason}</p>
            </div>
          </div>

          <div className="p-3.5 rounded-xl bg-[#0f1117] border border-[#2a2f3d] flex flex-col gap-1 text-[11px]">
            <span className="font-semibold text-amber-300">Orchestration Safety Enforced</span>
            <span className="text-gray-400 leading-relaxed">
              Automatic fallback to Blender is disabled. Blender is restricted to optional post-processing unless explicitly approved.
            </span>
          </div>

          {/* Options */}
          <div className="flex flex-col gap-2">
            <span className="text-[11px] font-semibold text-gray-400 uppercase tracking-wider">
              Choose an action:
            </span>

            <button
              onClick={onRetry}
              className="flex items-center gap-3 p-3 rounded-xl bg-blue-600/20 border border-blue-500/40 text-blue-300 hover:bg-blue-600/30 text-xs font-semibold transition-all cursor-pointer text-left"
            >
              <RefreshCw size={15} />
              <span>Retry Startup (Re-run startup command & poll health)</span>
            </button>

            <button
              onClick={onOpenLogs}
              className="flex items-center gap-3 p-3 rounded-xl bg-[#1d222e] border border-[#2a2f3d] text-gray-300 hover:bg-[#252b3b] text-xs font-medium transition-all cursor-pointer text-left"
            >
              <FileText size={15} className="text-gray-400" />
              <span>Open Hunyuan3D Logs</span>
            </button>

            <button
              onClick={onOpenConfig}
              className="flex items-center gap-3 p-3 rounded-xl bg-[#1d222e] border border-[#2a2f3d] text-gray-300 hover:bg-[#252b3b] text-xs font-medium transition-all cursor-pointer text-left"
            >
              <Settings size={15} className="text-gray-400" />
              <span>Open Configuration (Edit startup command / API URL)</span>
            </button>

            <button
              onClick={onUseBlender}
              className="flex items-center gap-3 p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 hover:bg-amber-500/20 text-xs font-semibold transition-all cursor-pointer text-left"
            >
              <ShieldAlert size={15} />
              <span>Use Blender Instead (Explicit Emergency Fallback)</span>
            </button>

            <button
              onClick={onCancel}
              className="flex items-center gap-3 p-3 rounded-xl bg-[#161920] border border-[#2a2f3d] text-gray-400 hover:text-white text-xs font-medium transition-all cursor-pointer text-left mt-1"
            >
              <XCircle size={15} />
              <span>Cancel Job</span>
            </button>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
};
