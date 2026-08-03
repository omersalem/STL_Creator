import type { EngineType } from '../types';

interface EngineSelectorProps {
  selected: EngineType;
  onChange: (engine: EngineType) => void;
}

const STRATEGY_DETAILS: Record<string, { label: string; desc: string; key: EngineType }> = {
  automatic: {
    key: 'automatic',
    label: 'Automatic (Recommended)',
    desc: 'Intelligently orchestrates the best specialized engine: CadQuery for mechanical engineering, Hunyuan3D for organic models, with Blender cleanup.',
  },
  cadquery_only: {
    key: 'cadquery_only',
    label: 'CadQuery Only',
    desc: 'Forces CadQuery parametric CAD solids. Ideal for precise dimensions, brackets, boxes, and STEP export.',
  },
  hunyuan3d_only: {
    key: 'hunyuan3d_only',
    label: 'Hunyuan3D Only',
    desc: 'Forces Hunyuan3D organic AI generation for characters, anime, creatures, miniatures, and statues.',
  },
  blender_repair_only: {
    key: 'blender_repair_only',
    label: 'Blender Repair Only',
    desc: 'Runs Blender post-processing pipeline for mesh cleanup, repair, decimation, and printability optimization.',
  },
};

function normalizeStrategyKey(engine: EngineType): string {
  const mode = String(engine);
  if (mode === 'auto') return 'automatic';
  if (mode === 'cadquery') return 'cadquery_only';
  if (mode === 'hunyuan3d') return 'hunyuan3d_only';
  if (mode === 'blender') return 'blender_repair_only';
  return mode;
}

export const EngineSelector: React.FC<EngineSelectorProps> = ({ selected, onChange }) => {
  const currentKey = normalizeStrategyKey(selected);

  return (
    <div className="flex flex-col gap-2">
      <label className="text-xs font-semibold tracking-wider text-gray-500 uppercase">
        Generation Strategy
      </label>
      
      {/* Segmented Control */}
      <div className="grid grid-cols-2 gap-1 bg-[#111318] p-1 rounded-lg border border-[#232733] w-full">
        {Object.keys(STRATEGY_DETAILS).map((key) => {
          const active = currentKey === key;
          const item = STRATEGY_DETAILS[key];
          return (
            <button
              key={key}
              type="button"
              onClick={() => onChange(item.key)}
              className={`py-1.5 px-2 rounded-md text-xs font-medium transition-all truncate text-center ${
                active
                  ? 'bg-blue-600 text-white shadow-sm font-semibold'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {item.label}
            </button>
          );
        })}
      </div>
      
      {/* Description Text */}
      <span className="text-[11px] text-gray-500 leading-normal min-h-[32px] px-1">
        {STRATEGY_DETAILS[currentKey]?.desc || STRATEGY_DETAILS.automatic.desc}
      </span>
    </div>
  );
};
