import type { QualityType } from '../types';

interface QualitySelectorProps {
  selected: QualityType;
  onChange: (quality: QualityType) => void;
}

const QUALITY_OPTIONS: { value: QualityType; label: string; desc: string }[] = [
  { 
    value: 'fast', 
    label: 'Fast', 
    desc: 'Simpler geometry, rapid export' 
  },
  { 
    value: 'balanced', 
    label: 'Balanced', 
    desc: 'Standard resolution, optimized file sizes' 
  },
  { 
    value: 'accuracy', 
    label: 'Max Accuracy', 
    desc: 'Ultra-fine details, high-density boundaries' 
  },
];

export const QualitySelector: React.FC<QualitySelectorProps> = ({ selected, onChange }) => {
  return (
    <div className="flex flex-col gap-2">
      <label className="text-xs font-semibold tracking-wider text-gray-500 uppercase">
        Resolution Quality
      </label>
      
      {/* Segmented Control */}
      <div className="grid grid-cols-3 bg-[#111318] p-1 rounded-lg border border-[#232733] w-full">
        {QUALITY_OPTIONS.map(opt => {
          const active = selected === opt.value;
          return (
            <button
              key={opt.value}
              type="button"
              onClick={() => onChange(opt.value)}
              className={`py-1.5 px-2 rounded-md text-xs font-medium transition-all ${
                active
                  ? 'bg-[#232733] text-white shadow-sm'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {opt.label}
            </button>
          );
        })}
      </div>

      {/* Helper text */}
      <span className="text-[11px] text-gray-500 px-1">
        {QUALITY_OPTIONS.find(o => o.value === selected)?.desc}
      </span>
    </div>
  );
};
