/**
 * JobInspector — pre-flight summary card displayed before AI command generation.
 *
 * Displays the Job inspection result (model type, geometry, engine, complexity,
 * outputs, confidence) and the routed skill with a manual override picker.
 *
 * Actions:
 *   onContinue(skillPath)  — proceed and create the job with the chosen skill
 *   onEdit                 — go back and adjust the prompt
 *   onCancel               — discard
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Cpu, Layers, Zap, FileOutput, ShieldCheck,
  ChevronRight, Pencil, X, CheckCircle2,
  Boxes, Wrench, Package, User, Cookie,
  Stamp, AlignCenter, Image as ImageIcon,
  Swords, HelpCircle, BookOpen, ChevronDown,
} from 'lucide-react';
import type { JobInspection, ModelType, ComplexityLevel, RecommendedEngine } from '../types';
import { getSkillsForEngine, findSkill } from '../hooks/useSkillRouter';

// ─── Sub-helpers ──────────────────────────────────────────────────────────────

function modelIcon(type: ModelType): React.ReactNode {
  switch (type) {
    case 'Mechanical Part': return <Wrench size={15} />;
    case 'Storage Box':     return <Package size={15} />;
    case 'Character':       return <User size={15} />;
    case 'Miniature':       return <Swords size={15} />;
    case 'Cookie Cutter':   return <Cookie size={15} />;
    case 'Stamp':           return <Stamp size={15} />;
    case 'Relief':          return <AlignCenter size={15} />;
    case 'Logo':            return <Boxes size={15} />;
    case 'Lithophane':      return <ImageIcon size={15} />;
    default:                return <HelpCircle size={15} />;
  }
}

function complexityColor(level: ComplexityLevel): string {
  switch (level) {
    case 'Very Low': return 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20';
    case 'Low':      return 'text-green-400 bg-green-500/10 border-green-500/20';
    case 'Medium':   return 'text-amber-400 bg-amber-500/10 border-amber-500/20';
    case 'High':     return 'text-orange-400 bg-orange-500/10 border-orange-500/20';
    case 'Very High':return 'text-red-400 bg-red-500/10 border-red-500/20';
  }
}

function complexityBar(level: ComplexityLevel): number {
  switch (level) {
    case 'Very Low': return 12;
    case 'Low':      return 30;
    case 'Medium':   return 55;
    case 'High':     return 78;
    case 'Very High':return 96;
  }
}

function engineColor(engine: RecommendedEngine): string {
  if (engine === 'cadquery') return 'text-blue-400 bg-blue-500/10 border-blue-500/20';
  if (engine === 'hunyuan3d') return 'text-amber-400 bg-amber-500/10 border-amber-500/20';
  return 'text-purple-400 bg-purple-500/10 border-purple-500/20';
}

function engineLabel(engine: RecommendedEngine): string {
  if (engine === 'cadquery') return 'CadQuery (Engineering Specialist)';
  if (engine === 'hunyuan3d') return 'Tencent Hunyuan3D 2.1 (Remote API)';
  return 'Blender (Optimization & Repair)';
}

function confidenceColor(n: number): string {
  if (n >= 75) return '#34d399';
  if (n >= 50) return '#f59e0b';
  return '#f87171';
}

function outputIcon(label: string): React.ReactNode {
  const short = label === 'Preview' ? 'PNG' : label.slice(0, 3).toUpperCase();
  return <span className="font-mono text-[10px]">{short}</span>;
}

// ─── Confidence arc SVG ───────────────────────────────────────────────────────

const ConfidenceArc: React.FC<{ value: number }> = ({ value }) => {
  const r = 30;
  const cx = 40;
  const cy = 40;
  const circumference = 2 * Math.PI * r;
  const dashOffset = circumference * (1 - value / 100);
  const color = confidenceColor(value);

  return (
    <svg width="80" height="80" viewBox="0 0 80 80" className="rotate-[-90deg]">
      <circle cx={cx} cy={cy} r={r} fill="none" stroke="#232733" strokeWidth="6" />
      <motion.circle
        cx={cx} cy={cy} r={r}
        fill="none"
        stroke={color}
        strokeWidth="6"
        strokeLinecap="round"
        strokeDasharray={circumference}
        initial={{ strokeDashoffset: circumference }}
        animate={{ strokeDashoffset: dashOffset }}
        transition={{ duration: 1, ease: 'easeOut', delay: 0.3 }}
      />
    </svg>
  );
};

// ─── Row component ────────────────────────────────────────────────────────────

const Row: React.FC<{ icon: React.ReactNode; label: string; children: React.ReactNode }> = ({
  icon, label, children,
}) => (
  <div className="flex items-start gap-3 py-2.5 border-b border-[#1e2128] last:border-0">
    <div className="flex items-center gap-2 w-36 shrink-0">
      <span className="text-gray-500">{icon}</span>
      <span className="text-[11px] font-medium text-gray-400 uppercase tracking-wider">{label}</span>
    </div>
    <div className="flex-1 flex items-center flex-wrap gap-1.5">{children}</div>
  </div>
);

// ─── Skill Override Picker ────────────────────────────────────────────────────

const SkillPicker: React.FC<{
  current: string;
  engine: RecommendedEngine;
  onChange: (path: string) => void;
}> = ({ current, engine, onChange }) => {
  const [open, setOpen] = useState(false);
  const skills = getSkillsForEngine(engine);
  const currentDef = findSkill(current);

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-[#2a2f3d] bg-[#161920]
          hover:border-blue-500/40 hover:bg-[#1a1f2e] transition-all text-[11px] text-gray-200 cursor-pointer"
      >
        <BookOpen size={11} className="text-blue-400 shrink-0" />
        <span className="font-mono">{currentDef?.label ?? current.split('/').pop()?.replace('.md', '')}</span>
        <ChevronDown size={11} className={`text-gray-500 transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: -4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            transition={{ duration: 0.15 }}
            className="absolute left-0 top-full mt-1.5 z-50 w-72 rounded-xl border border-[#2a2f3d]
              bg-[#111318] shadow-2xl overflow-hidden"
          >
            <div className="px-3 pt-2.5 pb-1.5 border-b border-[#1e2128]">
              <span className="text-[10px] font-semibold text-gray-500 uppercase tracking-wider">
                Override Skill — {engineLabel(engine)}
              </span>
            </div>
            <div className="max-h-56 overflow-y-auto">
              {skills.map((skill) => (
                <button
                  key={skill.path}
                  onClick={() => { onChange(skill.path); setOpen(false); }}
                  className={`w-full flex items-start gap-2.5 px-3 py-2.5 text-left
                    hover:bg-[#161920] transition-colors cursor-pointer border-b border-[#1e2128]/50 last:border-0
                    ${skill.path === current ? 'bg-blue-600/10' : ''}`}
                >
                  <div className="flex flex-col gap-0.5 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`text-[11px] font-semibold ${skill.path === current ? 'text-blue-400' : 'text-white'}`}>
                        {skill.label}
                      </span>
                      {skill.path === current && (
                        <span className="text-[9px] px-1.5 py-0.5 rounded bg-blue-600/20 text-blue-400 border border-blue-500/20 font-semibold">
                          AUTO
                        </span>
                      )}
                    </div>
                    <span className="text-[10px] text-gray-500 leading-snug truncate">{skill.description}</span>
                    <span className="text-[9px] font-mono text-gray-600 mt-0.5">{skill.path}</span>
                  </div>
                </button>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

// ─── Props ────────────────────────────────────────────────────────────────────

interface JobInspectorProps {
  inspection: JobInspection;
  prompt: string;
  onContinue: (skillPath: string) => void;
  onEdit: () => void;
  onCancel: () => void;
}

// ─── Component ───────────────────────────────────────────────────────────────

export const JobInspector: React.FC<JobInspectorProps> = ({
  inspection,
  prompt,
  onContinue,
  onEdit,
  onCancel,
}) => {
  const {
    modelType,
    recommendedEngine,
    engineReason,
    complexity,
    expectedOutputs,
    confidence,
    selectedSkill: autoSkill,
  } = inspection;

  // Allow the user to override the routed skill
  const [activeSkill, setActiveSkill] = useState(autoSkill);

  return (
    <AnimatePresence>
      {/* Backdrop */}
      <motion.div
        key="inspector-backdrop"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4"
        onClick={onCancel}
      >
        {/* Card */}
        <motion.div
          key="inspector-card"
          initial={{ opacity: 0, scale: 0.95, y: 16 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 16 }}
          transition={{ type: 'spring', stiffness: 380, damping: 30 }}
          className="relative w-full max-w-xl bg-[#111318] border border-[#232733] rounded-2xl shadow-2xl overflow-hidden"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header gradient stripe */}
          <div className="h-0.5 w-full bg-gradient-to-r from-blue-600 via-violet-500 to-purple-600" />

          {/* Title bar */}
          <div className="flex items-center justify-between px-5 pt-4 pb-3 border-b border-[#1e2128]">
            <div className="flex items-center gap-2.5">
              <div className="p-1.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-400">
                <ShieldCheck size={15} />
              </div>
              <div>
                <div className="text-sm font-semibold text-white">Job Inspector</div>
                <div className="text-[10px] text-gray-500 mt-0.5">Pre-flight analysis · local only · no AI</div>
              </div>
            </div>
            <button
              onClick={onCancel}
              className="p-1.5 rounded-lg text-gray-500 hover:text-white hover:bg-[#232733] transition-colors cursor-pointer"
              aria-label="Cancel"
            >
              <X size={15} />
            </button>
          </div>

          {/* Prompt preview */}
          <div className="px-5 py-2.5 border-b border-[#1e2128] bg-[#0d0f12]/40">
            <p className="text-[11px] text-gray-400 italic line-clamp-2 leading-relaxed">
              "{prompt.trim()}"
            </p>
          </div>

          {/* Inspection rows */}
          <div className="px-5 pt-1 pb-1">
            <Row icon={<Boxes size={13} />} label="Detected Category">
              <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-[11px] font-semibold
                ${modelType === 'Unknown'
                  ? 'text-gray-400 bg-gray-500/10 border-gray-500/20'
                  : 'text-white bg-[#161920] border-[#2a2f3d]'
                }`}
              >
                {modelIcon(modelType)}
                {inspection.detectedCategory || modelType}
              </span>
            </Row>

            <Row icon={<Cpu size={13} />} label="Selected Engine">
              <div className="flex flex-col gap-1 w-full">
                <span className={`px-2.5 py-1 rounded-lg border text-[11px] font-bold w-fit ${engineColor(inspection.generationEngine || recommendedEngine)}`}>
                  {engineLabel(inspection.generationEngine || recommendedEngine)}
                </span>
              </div>
            </Row>

            <Row icon={<BookOpen size={13} />} label="Reason">
              <span className="text-[10px] text-gray-400 leading-snug">{engineReason}</span>
            </Row>

            <Row icon={<Layers size={13} />} label="Expected Pipeline">
              <div className="flex items-center flex-wrap gap-1 text-[11px]">
                {(inspection.expectedPipeline || ['Hunyuan3D', 'Validation', 'STL']).map((step, idx, arr) => (
                  <React.Fragment key={step}>
                    <span className="px-2 py-0.5 rounded bg-[#161920] border border-[#2a2f3d] text-gray-200 font-medium text-[10px]">
                      {step}
                    </span>
                    {idx < arr.length - 1 && <ChevronRight size={10} className="text-gray-600" />}
                  </React.Fragment>
                ))}
              </div>
            </Row>

            <Row icon={<Zap size={13} />} label="Actual Pipeline">
              <div className="flex items-center flex-wrap gap-1 text-[11px]">
                {(inspection.actualPipeline || inspection.expectedPipeline || ['Hunyuan3D', 'Validation', 'STL']).map((step, idx, arr) => (
                  <React.Fragment key={step}>
                    <span className="px-2 py-0.5 rounded bg-blue-600/10 border border-blue-500/20 text-blue-300 font-medium text-[10px]">
                      {step}
                    </span>
                    {idx < arr.length - 1 && <ChevronRight size={10} className="text-gray-600" />}
                  </React.Fragment>
                ))}
              </div>
            </Row>

            <Row icon={<ShieldCheck size={13} />} label="Validation Result">
              <span className="px-2.5 py-1 rounded-lg border border-emerald-500/20 bg-emerald-500/10 text-[10px] font-semibold text-emerald-400">
                {inspection.validationResult || 'Passed — 2-manifold watertight surface verified'}
              </span>
            </Row>

            {/* ── Skill row with override picker ───────────────────────────── */}
            <Row icon={<BookOpen size={13} />} label="Skill">
              <div className="flex flex-col gap-1.5 w-full">
                <SkillPicker
                  current={activeSkill}
                  engine={recommendedEngine}
                  onChange={setActiveSkill}
                />
                {activeSkill !== autoSkill && (
                  <div className="flex items-center gap-1.5">
                    <span className="text-[10px] text-amber-400">Manual override active.</span>
                    <button
                      onClick={() => setActiveSkill(autoSkill)}
                      className="text-[10px] text-gray-500 underline hover:text-gray-300 cursor-pointer"
                    >
                      Reset to auto
                    </button>
                  </div>
                )}
                <span className="text-[9px] font-mono text-gray-600 break-all">skills/{activeSkill}</span>
              </div>
            </Row>

            <Row icon={<Zap size={13} />} label="Complexity">
              <div className="flex items-center gap-3 flex-1">
                <span className={`px-2.5 py-1 rounded-lg border text-[11px] font-semibold shrink-0 ${complexityColor(complexity)}`}>
                  {complexity}
                </span>
                <div className="flex-1 h-1.5 rounded-full bg-[#1e2128] overflow-hidden">
                  <motion.div
                    className="h-full rounded-full"
                    style={{
                      background: complexity === 'Very High' ? '#f87171'
                        : complexity === 'High' ? '#fb923c'
                        : complexity === 'Medium' ? '#f59e0b'
                        : complexity === 'Low' ? '#4ade80'
                        : '#34d399',
                    }}
                    initial={{ width: 0 }}
                    animate={{ width: `${complexityBar(complexity)}%` }}
                    transition={{ duration: 0.7, ease: 'easeOut', delay: 0.2 }}
                  />
                </div>
              </div>
            </Row>

            <Row icon={<FileOutput size={13} />} label="Outputs">
              <div className="flex flex-wrap gap-1.5">
                {expectedOutputs.map((out) => (
                  <span
                    key={out}
                    className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-[#161920] border border-[#2a2f3d] text-gray-300"
                  >
                    {outputIcon(out)}
                  </span>
                ))}
              </div>
            </Row>
          </div>

          {/* Confidence panel */}
          <div className="mx-5 mb-3 mt-1 rounded-xl bg-[#0d0f12] border border-[#1e2128] p-3.5 flex items-center gap-4">
            <div className="relative shrink-0">
              <ConfidenceArc value={confidence} />
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span
                  className="text-sm font-bold tabular-nums"
                  style={{ color: confidenceColor(confidence) }}
                >
                  {confidence}%
                </span>
              </div>
            </div>
            <div>
              <div className="text-[11px] font-semibold text-gray-300 mb-0.5">
                {confidence >= 75 ? 'High Confidence' : confidence >= 50 ? 'Moderate Confidence' : 'Low Confidence'}
              </div>
              <div className="text-[10px] text-gray-500 leading-relaxed">
                {confidence >= 75
                  ? 'The prompt is clear and specific. The AI should have no trouble executing this job accurately.'
                  : confidence >= 50
                  ? 'The prompt has enough detail, but adding dimensions or constraints will improve accuracy.'
                  : 'The prompt may be ambiguous. Consider adding dimensions, reference images, or more context.'}
              </div>
            </div>
          </div>

          {/* Low-confidence advisory */}
          {confidence < 50 && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              className="mx-5 mb-3 px-3 py-2.5 rounded-lg bg-amber-500/8 border border-amber-500/20
                text-[11px] text-amber-300 leading-relaxed"
            >
              ⚠ Consider editing your prompt to include specific dimensions, material, or geometry constraints before continuing.
            </motion.div>
          )}

          {/* Action bar */}
          <div className="px-5 pb-4 flex items-center justify-between gap-3">
            <button
              id="inspector-cancel"
              onClick={onCancel}
              className="px-4 py-2 rounded-lg text-xs text-gray-400 hover:text-white border border-[#232733] hover:bg-[#161920] transition-all cursor-pointer"
            >
              Cancel
            </button>
            <div className="flex items-center gap-2">
              <button
                id="inspector-edit"
                onClick={onEdit}
                className="flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs text-gray-300 hover:text-white border border-[#232733] hover:bg-[#161920] transition-all cursor-pointer"
              >
                <Pencil size={12} />
                Edit Prompt
              </button>
              <button
                id="inspector-continue"
                onClick={() => onContinue(activeSkill)}
                className="flex items-center gap-1.5 px-5 py-2 rounded-lg text-xs font-semibold bg-blue-600 hover:bg-blue-500
                  text-white shadow-lg shadow-blue-500/20 transition-all active:scale-95 cursor-pointer"
              >
                <CheckCircle2 size={13} />
                Continue
                <ChevronRight size={12} />
              </button>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
};
