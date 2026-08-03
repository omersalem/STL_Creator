import { useState } from 'react';
import { useApp } from '../hooks/useApp';
import type { EngineType, PreferredAIType, QualityType, ThemeType } from '../types';
import {
  Bot,
  Cpu,
  Layers,
  FolderOpen,
  SunMoon,
  Check,
  Loader2,
  Server,
  Zap,
  Terminal,
  Clock,
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export const SettingsPage: React.FC = () => {
  const { settings, updateSettings } = useApp();

  const [preferredAi, setPreferredAi] = useState<PreferredAIType>(settings.preferredAi);
  const [engine, setEngine] = useState<EngineType>(settings.generationStrategy || settings.defaultEngine || 'automatic');
  const [quality, setQuality] = useState<QualityType>(settings.defaultQuality);
  const [outputFolder, setOutputFolder] = useState(settings.outputFolder);
  const [theme, setTheme] = useState<ThemeType>(settings.theme);

  // Hunyuan3D Service Configuration State
  const [hunyuan3dEnabled, setHunyuan3dEnabled] = useState(settings.hunyuan3dEnabled ?? true);
  const [hunyuan3dStartupCommand, setHunyuan3dStartupCommand] = useState(settings.hunyuan3dStartupCommand ?? 'start_hunyuan3d.bat');
  const [hunyuan3dApiBaseUrl, setHunyuan3dApiBaseUrl] = useState(settings.hunyuan3dApiBaseUrl ?? 'http://127.0.0.1:8000');
  const [hunyuan3dHealthEndpoint, setHunyuan3dHealthEndpoint] = useState(settings.hunyuan3dHealthEndpoint ?? '/health');
  const [hunyuan3dStartupTimeoutSeconds, setHunyuan3dStartupTimeoutSeconds] = useState(settings.hunyuan3dStartupTimeoutSeconds ?? 60);
  const [hunyuan3dRetryIntervalSeconds, setHunyuan3dRetryIntervalSeconds] = useState(settings.hunyuan3dRetryIntervalSeconds ?? 2.0);
  const [hunyuan3dAutoStartService, setHunyuan3dAutoStartService] = useState(settings.hunyuan3dAutoStartService ?? true);

  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await updateSettings({
        preferredAi,
        generationStrategy: (engine as any) || 'automatic',
        defaultEngine: engine,
        defaultQuality: quality,
        outputFolder,
        theme,
        hunyuan3dEnabled,
        hunyuan3dStartupCommand,
        hunyuan3dApiBaseUrl,
        hunyuan3dHealthEndpoint,
        hunyuan3dStartupTimeoutSeconds,
        hunyuan3dRetryIntervalSeconds,
        hunyuan3dAutoStartService,
      });
      setSuccess(true);
      setTimeout(() => setSuccess(false), 2000);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden bg-[#0d0f12]">
      <header className="h-16 border-b border-[#232733] bg-[#0d0f12]/50 backdrop-blur-md flex items-center px-6">
        <h1 className="text-sm font-semibold text-white uppercase tracking-wider">Settings</h1>
      </header>

      <div className="flex-1 overflow-y-auto p-6">
        <form onSubmit={e => void handleSave(e)} className="max-w-xl mx-auto flex flex-col gap-5 pb-12">

          {/* Preferred AI */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center gap-2 border-b border-[#232733] pb-3">
              <Bot size={16} className="text-gray-400" />
              <span className="text-xs font-semibold text-white tracking-wide">Preferred AI Desktop</span>
            </div>
            <p className="text-[11px] text-gray-500 leading-relaxed -mt-2">
              When you click <span className="text-gray-300 font-semibold">Copy AI Command</span>, the
              command will be formatted for this AI desktop application.
            </p>
            <div className="grid grid-cols-2 gap-3">
              {(['codex', 'antigravity'] as PreferredAIType[]).map(ai => (
                <button
                  key={ai}
                  type="button"
                  onClick={() => setPreferredAi(ai)}
                  className={`flex flex-col gap-1 p-4 rounded-xl border transition-all text-left cursor-pointer ${
                    preferredAi === ai
                      ? 'border-blue-500/50 bg-blue-500/10'
                      : 'border-[#232733] bg-[#111318] hover:border-blue-500/25'
                  }`}
                >
                  <span className="text-xs font-semibold text-white capitalize">
                    {ai === 'codex' ? 'Codex Desktop' : 'Antigravity Desktop'}
                  </span>
                  <span className="text-[10px] text-gray-500">
                    {ai === 'codex'
                      ? 'OpenAI Codex — runs skills via natural language'
                      : 'Antigravity — runs skills via agent tasks'}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Generation Strategy */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center gap-2 border-b border-[#232733] pb-3">
              <Cpu size={16} className="text-gray-400" />
              <span className="text-xs font-semibold text-white tracking-wide">Generation Strategy</span>
            </div>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="default-engine-select" className="text-xs text-gray-400 font-medium">
                Multi-Engine Orchestration Mode
              </label>
              <select
                id="default-engine-select"
                value={engine}
                onChange={(e) => setEngine(e.target.value as EngineType)}
                className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 transition-colors w-full cursor-pointer"
              >
                <option value="automatic">Automatic (Recommended) — Selects best engine for task</option>
                <option value="cadquery_only">CadQuery Only — Parametric engineering & STEP generation</option>
                <option value="hunyuan3d_only">Hunyuan3D Only — Organic & artistic 3D generation</option>
                <option value="blender_repair_only">Blender Repair Only — Mesh optimization & repair</option>
              </select>
            </div>
          </div>

          {/* Hunyuan3D Service Configuration */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center justify-between border-b border-[#232733] pb-3">
              <div className="flex items-center gap-2">
                <Server size={16} className="text-amber-400" />
                <span className="text-xs font-semibold text-white tracking-wide">Hunyuan3D Service Configuration</span>
              </div>
              <label className="flex items-center gap-2 cursor-pointer text-xs text-gray-300">
                <input
                  type="checkbox"
                  checked={hunyuan3dEnabled}
                  onChange={(e) => setHunyuan3dEnabled(e.target.checked)}
                  className="rounded bg-[#111318] border-[#232733] text-blue-600 focus:ring-0"
                />
                Enabled
              </label>
            </div>

            <p className="text-[11px] text-gray-500 leading-relaxed -mt-2">
              Hunyuan3D is the primary generator for organic models. If the service is stopped, the orchestrator automatically executes the startup command and polls the health endpoint before continuing.
            </p>

            <div className="flex flex-col gap-3">
              <div className="flex flex-col gap-1.5">
                <label className="text-[11px] text-gray-400 font-medium flex items-center gap-1.5">
                  <Terminal size={12} className="text-gray-500" /> Startup Command
                </label>
                <input
                  type="text"
                  value={hunyuan3dStartupCommand}
                  onChange={(e) => setHunyuan3dStartupCommand(e.target.value)}
                  className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                  placeholder="e.g. start_hunyuan3d.bat or python launch_api.py"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium">API Base URL</label>
                  <input
                    type="text"
                    value={hunyuan3dApiBaseUrl}
                    onChange={(e) => setHunyuan3dApiBaseUrl(e.target.value)}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                    placeholder="http://127.0.0.1:8000"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium">Health Endpoint</label>
                  <input
                    type="text"
                    value={hunyuan3dHealthEndpoint}
                    onChange={(e) => setHunyuan3dHealthEndpoint(e.target.value)}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                    placeholder="/health"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium flex items-center gap-1.5">
                    <Clock size={12} className="text-gray-500" /> Startup Timeout (sec)
                  </label>
                  <input
                    type="number"
                    value={hunyuan3dStartupTimeoutSeconds}
                    onChange={(e) => setHunyuan3dStartupTimeoutSeconds(Number(e.target.value))}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium">Retry Interval (sec)</label>
                  <input
                    type="number"
                    step="0.5"
                    value={hunyuan3dRetryIntervalSeconds}
                    onChange={(e) => setHunyuan3dRetryIntervalSeconds(Number(e.target.value))}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                  />
                </div>
              </div>

              <label className="flex items-center gap-2 cursor-pointer text-xs text-gray-300 mt-1">
                <input
                  type="checkbox"
                  checked={hunyuan3dAutoStartService}
                  onChange={(e) => setHunyuan3dAutoStartService(e.target.checked)}
                  className="rounded bg-[#111318] border-[#232733] text-blue-600 focus:ring-0"
                />
                <Zap size={12} className="text-amber-400" />
                Automatically start local Hunyuan3D service when stopped
              </label>
            </div>
          </div>

          {/* Quality Defaults */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center gap-2 border-b border-[#232733] pb-3">
              <Layers size={16} className="text-gray-400" />
              <span className="text-xs font-semibold text-white tracking-wide">Default Quality</span>
            </div>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="default-quality-select" className="text-xs text-gray-400 font-medium">
                Generation Quality Level
              </label>
              <select
                id="default-quality-select"
                value={quality}
                onChange={(e) => setQuality(e.target.value as QualityType)}
                className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 transition-colors w-full cursor-pointer"
              >
                <option value="fast">Fast — Speed over accuracy, minimal polygons</option>
                <option value="balanced">Balanced — Optimized for most print jobs</option>
                <option value="accuracy">Maximum Accuracy — Ultra-fine geometry, slow</option>
              </select>
            </div>
          </div>

          {/* Output Directory */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center gap-2 border-b border-[#232733] pb-3">
              <FolderOpen size={16} className="text-gray-400" />
              <span className="text-xs font-semibold text-white tracking-wide">Output Directory</span>
            </div>
            <div className="flex flex-col gap-1.5">
              <label htmlFor="output-folder-input" className="text-xs text-gray-400 font-medium">
                Job outputs path (leave blank to use project default)
              </label>
              <input
                id="output-folder-input"
                type="text"
                value={outputFolder}
                onChange={(e) => setOutputFolder(e.target.value)}
                className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 transition-colors w-full font-mono"
                placeholder="Leave blank to use project root /output"
              />
            </div>
          </div>

          {/* Theme */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center gap-2 border-b border-[#232733] pb-3">
              <SunMoon size={16} className="text-gray-400" />
              <span className="text-xs font-semibold text-white tracking-wide">Theme</span>
            </div>
            <div className="grid grid-cols-3 bg-[#111318] p-1 rounded-lg border border-[#232733]">
              {(['dark', 'light', 'system'] as ThemeType[]).map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setTheme(t)}
                  className={`py-1.5 rounded-md text-xs font-medium capitalize transition-all cursor-pointer ${
                    theme === t
                      ? 'bg-blue-600 text-white shadow-sm'
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>

          {/* Save */}
          <div className="flex items-center justify-end gap-3 mt-2">
            <AnimatePresence>
              {success && (
                <motion.div
                  initial={{ opacity: 0, x: 10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  className="flex items-center gap-1.5 text-xs text-emerald-400 font-semibold"
                >
                  <Check size={14} />
                  <span>Settings Saved</span>
                </motion.div>
              )}
            </AnimatePresence>

            <button
              type="submit"
              disabled={saving}
              className="py-2.5 px-6 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:bg-blue-700
                text-white font-semibold text-xs transition-all shadow-md flex items-center justify-center gap-2 cursor-pointer"
            >
              {saving && <Loader2 size={13} className="animate-spin" />}
              <span>Save Settings</span>
            </button>
          </div>

        </form>
      </div>
    </div>
  );
};
