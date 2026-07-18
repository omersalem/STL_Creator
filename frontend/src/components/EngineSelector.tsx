import type { EngineType } from '../types';

interface EngineSelectorProps {
  selected: EngineType;
  onChange: (engine: EngineType) => void;
}

const ENGINE_DETAILS = {
  auto: {
    label: 'Auto Detect',
    desc: 'Intelligently routes to CadQuery for mechanical parts, or Blender for organic models.',
  },
  cadquery: {
    label: 'CadQuery',
    desc: 'Generates parametric CAD solids. Ideal for precise dimensions, joints, and assemblies.',
  },
  blender: {
    label: 'Blender Mesh',
    desc: 'Generates polygonal subdivision meshes. Ideal for sculptures, organic shapes, and artistic models.',
  },
};

export const EngineSelector: React.FC<EngineSelectorProps> = ({ selected, onChange }) => {
  return (
    <div className="flex flex-col gap-2">
      <label className="text-xs font-semibold tracking-wider text-gray-500 uppercase">
        Execution Engine
      </label>
      
      {/* Segmented Control */}
      <div className="grid grid-cols-3 bg-[#111318] p-1 rounded-lg border border-[#232733] w-full">
        {(Object.keys(ENGINE_DETAILS) as EngineType[]).map(engine => {
          const active = selected === engine;
          return (
            <button
              key={engine}
              type="button"
              onClick={() => onChange(engine)}
              className={`py-1.5 px-3 rounded-md text-xs font-medium transition-all ${
                active
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {ENGINE_DETAILS[engine].label}
            </button>
          );
        })}
      </div>
      
      {/* Description Text */}
      <span className="text-[11px] text-gray-500 leading-normal min-h-[32px] px-1">
        {ENGINE_DETAILS[selected].desc}
      </span>
    </div>
  );
};
