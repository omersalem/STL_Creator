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
  Globe,
  Zap,
  Clock,
  ShieldCheck,
  Key,
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export const SettingsPage: React.FC = () => {
  const { settings, updateSettings } = useApp();

  const [preferredAi, setPreferredAi] = useState<PreferredAIType>(settings.preferredAi);
  const [engine, setEngine] = useState<EngineType>(settings.generationStrategy || settings.defaultEngine || 'automatic');
  const [quality, setQuality] = useState<QualityType>(settings.defaultQuality);
  const [outputFolder, setOutputFolder] = useState(settings.outputFolder);
  const [theme, setTheme] = useState<ThemeType>(settings.theme);

  // Tencent Hunyuan3D 2.1 Hugging Face Space Remote API State
  const [hunyuan3dEnabled, setHunyuan3dEnabled] = useState(settings.hunyuan3dEnabled ?? true);
  const [hunyuan3dProvider, setHunyuan3dProvider] = useState(settings.hunyuan3dProvider ?? 'Tencent Hunyuan3D 2.1 Hugging Face Space');
  const [hunyuan3dSpaceUrl, setHunyuan3dSpaceUrl] = useState(settings.hunyuan3dSpaceUrl ?? 'https://huggingface.co/spaces/Tencent/Hunyuan3D-2.1');
  const [hunyuan3dApiBaseUrl, setHunyuan3dApiBaseUrl] = useState(settings.hunyuan3dApiBaseUrl ?? 'https://tencent-hunyuan3d-2-1.hf.space');
  const [hunyuan3dApiToken, setHunyuan3dApiToken] = useState(settings.hunyuan3dApiToken ?? '');
  const [hunyuan3dRequestTimeout, setHunyuan3dRequestTimeout] = useState(settings.hunyuan3dRequestTimeout ?? 300);
  const [hunyuan3dRetryCount, setHunyuan3dRetryCount] = useState(settings.hunyuan3dRetryCount ?? 3);
  const [hunyuan3dPollingInterval, setHunyuan3dPollingInterval] = useState(settings.hunyuan3dPollingInterval ?? 3.0);
  const [hunyuan3dMaxJobDuration, setHunyuan3dMaxJobDuration] = useState(settings.hunyuan3dMaxJobDuration ?? 600);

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
        hunyuan3dProvider,
        hunyuan3dSpaceUrl,
        hunyuan3dApiBaseUrl,
        hunyuan3dApiToken,
        hunyuan3dRequestTimeout,
        hunyuan3dRetryCount,
        hunyuan3dPollingInterval,
        hunyuan3dMaxJobDuration,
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
                <option value="hunyuan3d_only">Hunyuan3D Remote Only — Organic & artistic 3D generation</option>
                <option value="blender_repair_only">Blender Repair Only — Mesh optimization & repair</option>
              </select>
            </div>
          </div>

          {/* Tencent Hunyuan3D 2.1 Remote API Configuration */}
          <div className="p-5 rounded-xl bg-[#161920] border border-[#232733] flex flex-col gap-4">
            <div className="flex items-center justify-between border-b border-[#232733] pb-3">
              <div className="flex items-center gap-2">
                <Globe size={16} className="text-blue-400" />
                <span className="text-xs font-semibold text-white tracking-wide">Tencent Hunyuan3D 2.1 Remote API</span>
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
              All artistic and organic generation requests are dispatched to Tencent's Hunyuan3D 2.1 Hugging Face Space API. No local GPU or local inference processes are required.
            </p>

            <div className="flex flex-col gap-3">
              <div className="flex flex-col gap-1.5">
                <label className="text-[11px] text-gray-400 font-medium">Provider Name</label>
                <input
                  type="text"
                  value={hunyuan3dProvider}
                  onChange={(e) => setHunyuan3dProvider(e.target.value)}
                  className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                />
              </div>

              <div className="flex flex-col gap-1.5">
                <label className="text-[11px] text-gray-400 font-medium">Hugging Face Space URL</label>
                <input
                  type="text"
                  value={hunyuan3dSpaceUrl}
                  onChange={(e) => setHunyuan3dSpaceUrl(e.target.value)}
                  className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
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
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium flex items-center gap-1">
                    <Key size={11} className="text-gray-500" /> API Token (Optional)
                  </label>
                  <input
                    type="password"
                    value={hunyuan3dApiToken}
                    onChange={(e) => setHunyuan3dApiToken(e.target.value)}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                    placeholder="hf_..."
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium flex items-center gap-1">
                    <Clock size={11} className="text-gray-500" /> Timeout (s)
                  </label>
                  <input
                    type="number"
                    value={hunyuan3dRequestTimeout}
                    onChange={(e) => setHunyuan3dRequestTimeout(Number(e.target.value))}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium flex items-center gap-1">
                    <Zap size={11} className="text-gray-500" /> Retry Count
                  </label>
                  <input
                    type="number"
                    value={hunyuan3dRetryCount}
                    onChange={(e) => setHunyuan3dRetryCount(Number(e.target.value))}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="text-[11px] text-gray-400 font-medium">Poll Interval (s)</label>
                  <input
                    type="number"
                    step="0.5"
                    value={hunyuan3dPollingInterval}
                    onChange={(e) => setHunyuan3dPollingInterval(Number(e.target.value))}
                    className="bg-[#111318] border border-[#232733] text-xs text-white rounded-lg p-2.5 outline-none focus:border-blue-500 font-mono"
                  />
                </div>
              </div>

              <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/20 text-[11px] text-blue-300 flex items-center gap-2 mt-1">
                <ShieldCheck size={14} className="text-blue-400 shrink-0" />
                <span>Exponential Backoff active for HTTP 429, 503, and queue full errors. Assets are cached locally.</span>
              </div>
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
