import React, { useState, useRef, useEffect } from 'react';
import { Image, X, ArrowUp, Sparkles, Sliders } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface InputAreaProps {
  onGenerate: (text: string, additionalInstructions: string, image?: string) => void;
  disabled?: boolean;
}

export const InputArea: React.FC<InputAreaProps> = ({ onGenerate, disabled }) => {
  const [text, setText] = useState('');
  const [image, setImage] = useState<string | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [additionalInstructions, setAdditionalInstructions] = useState('');
  
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 180)}px`;
    }
  }, [text]);

  // Focus on mount or when enabled
  useEffect(() => {
    if (!disabled && textareaRef.current) {
      textareaRef.current.focus();
    }
  }, [disabled]);

  // Handle image pasting
  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const items = e.clipboardData.items;
    for (let i = 0; i < items.length; i++) {
      if (items[i].type.indexOf('image') !== -1) {
        const file = items[i].getAsFile();
        if (file) {
          readImageFile(file);
        }
      }
    }
  };

  const readImageFile = (file: File) => {
    if (!file.type.startsWith('image/')) return;
    const reader = new FileReader();
    reader.onload = (event) => {
      if (event.target?.result) {
        setImage(event.target.result as string);
      }
    };
    reader.readAsDataURL(file);
  };

  // Drag and Drop handlers
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    if (!disabled) setIsDragOver(true);
  };

  const handleDragLeave = () => {
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    if (disabled) return;
    
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const file = e.dataTransfer.files[0];
      readImageFile(file);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      readImageFile(e.target.files[0]);
    }
  };

  const handleSend = () => {
    if (!text.trim() && !image) return;
    onGenerate(text, additionalInstructions, image || undefined);
    // Clear inputs
    setText('');
    setImage(null);
    setAdditionalInstructions('');
    setShowAdvanced(false);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div 
      className={`w-full max-w-3xl mx-auto flex flex-col gap-2 rounded-xl bg-[#161920] border transition-all ${
        isDragOver ? 'border-blue-500 bg-blue-500/5 ring-1 ring-blue-500' : 'border-[#232733]'
      }`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      {/* Drag & Drop Overlay Hint */}
      {isDragOver && (
        <div className="absolute inset-0 bg-blue-500/10 backdrop-blur-[2px] rounded-xl flex items-center justify-center pointer-events-none z-10">
          <span className="text-sm font-medium text-blue-400">Drop 2D Sketch Image Here</span>
        </div>
      )}

      {/* Image Preview Area */}
      <AnimatePresence>
        {image && (
          <motion.div 
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="p-3 border-b border-[#232733] flex items-center"
          >
            <div className="relative group rounded-lg overflow-hidden border border-[#232733] bg-[#111318]">
              <img src={image} alt="Sketch input preview" className="h-16 w-16 object-contain" />
              <button
                type="button"
                onClick={() => setImage(null)}
                className="absolute top-1 right-1 p-0.5 rounded-full bg-black/60 hover:bg-black/80 text-white cursor-pointer opacity-0 group-hover:opacity-100 transition-opacity"
                title="Remove image"
              >
                <X size={12} />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Text Area and Buttons */}
      <div className="p-3 flex items-start gap-2 relative">
        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          onPaste={handlePaste}
          disabled={disabled}
          placeholder="Describe your 3D model, paste a sketch image, or upload a reference design..."
          className="flex-1 bg-transparent border-0 outline-none text-sm text-white placeholder-gray-500 resize-none py-1 min-h-[32px] max-h-[180px] focus:ring-0 focus:outline-none"
          rows={1}
          aria-label="Prompt text input"
        />

        <div className="flex items-center gap-1.5 self-end">
          {/* Advanced toggle */}
          <button
            type="button"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className={`p-1.5 rounded-lg transition-colors cursor-pointer ${
              showAdvanced ? 'text-blue-500 bg-blue-500/10' : 'text-gray-400 hover:bg-[#232733] hover:text-white'
            }`}
            title="Toggle additional parameters"
          >
            <Sliders size={16} />
          </button>

          {/* Upload Button */}
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            accept="image/*"
            className="hidden"
            id="sketch-upload"
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={disabled}
            className="p-1.5 rounded-lg text-gray-400 hover:bg-[#232733] hover:text-white transition-colors cursor-pointer"
            title="Upload image sketch"
          >
            <Image size={16} />
          </button>

          {/* Generate / Send Button */}
          <button
            type="button"
            onClick={handleSend}
            disabled={disabled || (!text.trim() && !image)}
            className={`p-1.5 rounded-lg transition-all cursor-pointer ${
              (text.trim() || image) && !disabled
                ? 'bg-blue-600 hover:bg-blue-500 text-white shadow-md active:scale-95'
                : 'bg-[#232733] text-gray-500 cursor-not-allowed'
            }`}
            title="Generate Model"
          >
            <ArrowUp size={16} />
          </button>
        </div>
      </div>

      {/* Advanced Instructions Panel */}
      <AnimatePresence>
        {showAdvanced && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="px-3 pb-3 border-t border-[#232733] overflow-hidden"
          >
            <div className="pt-2 flex flex-col gap-1.5">
              <label className="text-[11px] font-semibold text-gray-500 tracking-wider uppercase flex items-center gap-1">
                <Sparkles size={10} /> Additional Guidance
              </label>
              <textarea
                value={additionalInstructions}
                onChange={(e) => setAdditionalInstructions(e.target.value)}
                placeholder="Include parameters like width, height, hole spacing, target print tolerances, or specific design constraints..."
                className="w-full bg-[#111318] border border-[#232733] rounded-lg p-2 text-xs text-white placeholder-gray-600 outline-none focus:border-blue-500/50 resize-none h-16"
              />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
