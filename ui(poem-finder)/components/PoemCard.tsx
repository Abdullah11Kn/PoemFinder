import React from 'react';
import { Poem } from '../types';
import { User, Clock, Copy } from 'lucide-react';

interface PoemCardProps {
  poem: Poem;
  index: number;
  isBest?: boolean;
  isLiked?: boolean;
  onBest?: () => void;
  onLike?: () => void;
  onCopy?: () => void;
}

const PoemCard: React.FC<PoemCardProps> = ({ poem, index, isBest = false, isLiked = false, onBest, onLike, onCopy }) => {
  const handleCopy = () => {
    const text = `${poem.title}\n${poem.poet}\n\n${poem.verses.map(v => `${v.first}   ${v.second}`).join('\n')}`;
    navigator.clipboard.writeText(text);
    
    // Trigger feedback callback
    if (onCopy) {
      onCopy();
    }
  };

  return (
    <div 
      className="bg-white border border-heritage-gold/20 rounded-2xl p-4 md:p-10 shadow-sm hover:shadow-xl transition-all duration-500 relative overflow-hidden group mb-12 hover:scale-[1.01] hover:border-heritage-gold/40"
    >
      {/* Decorative corner */}
      <div className="absolute top-0 left-0 w-24 h-24 bg-gradient-to-br from-heritage-gold/10 to-transparent rounded-br-full pointer-events-none transition-all duration-500 group-hover:scale-150 group-hover:from-heritage-gold/20"></div>
      
      <div className="relative z-10">
        {/* Header */}
        <div className="flex flex-col items-center text-center mb-6 md:mb-10 gap-4 border-b border-heritage-gold/20 border-dashed pb-6 md:pb-8">
            <h2 className="text-3xl md:text-5xl font-bold text-heritage-brown mb-2 font-poetry leading-relaxed">
            {poem.title}
            </h2>
            
            <div className="flex items-center justify-center gap-3 md:gap-4 text-xs md:text-sm text-heritage-ink/70 font-sans flex-wrap">
                <span className="flex items-center gap-2 bg-heritage-base px-3 md:px-4 py-1.5 rounded-full border border-heritage-gold/10" title="الشاعر">
                    <User size={14} className="text-heritage-gold" />
                    <span className="font-bold">{poem.poet}</span>
                </span>
                <span className="flex items-center gap-2 bg-heritage-base px-3 md:px-4 py-1.5 rounded-full border border-heritage-gold/10" title="العصر">
                    <Clock size={14} className="text-heritage-gold" />
                    <span>{poem.era}</span>
                </span>
                {poem.meter && (
                    <span className="flex items-center gap-2 bg-heritage-base px-3 md:px-4 py-1.5 rounded-full border border-heritage-gold/10" title="البحر">
                        <span className="text-heritage-gold text-lg leading-none">🌊</span>
                        <span>{poem.meter}</span>
                    </span>
                )}
                {poem.rhyme && (
                    <span className="flex items-center gap-2 bg-heritage-base px-3 md:px-4 py-1.5 rounded-full border border-heritage-gold/10" title="القافية">
                        <span className="text-heritage-gold text-lg leading-none">🎵</span>
                        <span>{poem.rhyme}</span>
                    </span>
                )}
            </div>
            
             <p className="text-heritage-ink/60 text-xs md:text-sm max-w-2xl font-sans mt-2 px-2">
                {poem.description}
            </p>
        </div>

        {/* Verses Area - Responsive Grid Layout */}
        <div className="w-full" id="poem_content">
            <div className="w-full flex flex-col gap-6 md:gap-2 mx-auto max-w-5xl">
                {poem.verses.map((verse, idx) => (
                    <div key={idx} className="grid grid-cols-1 md:grid-cols-2 gap-1 md:gap-16 group/line hover:bg-heritage-brown/5 rounded-md transition-colors px-1 md:py-2 items-start">
                        {/* Sadr (First Hemistich) - Always Right Aligned */}
                        <h3 className="text-right font-poetry text-xl md:text-3xl font-bold text-heritage-ink leading-relaxed w-full">
                            {verse.first}
                        </h3>

                        {/* Ajuz (Second Hemistich) - Left Aligned on Mobile, Right Aligned on Desktop */}
                        <h3 className="text-left md:text-right font-poetry text-xl md:text-3xl font-bold text-heritage-ink leading-relaxed w-full">
                            {verse.second}
                        </h3>
                    </div>
                ))}
            </div>
        </div>
        
        {/* Footer Actions */}
        <div className="mt-8 md:mt-10 flex justify-center gap-3 border-t border-heritage-gold/10 pt-6 flex-wrap">
            <button 
              onClick={handleCopy}
              className="flex items-center gap-2 text-heritage-gold hover:text-heritage-brown transition-colors px-4 py-2 rounded-full hover:bg-heritage-brown/5 font-sans border border-transparent hover:border-heritage-gold/20" 
            >
                <Copy size={16} />
                <span className="font-medium text-sm">نسخ</span>
            </button>
            
            <button 
              onClick={onLike}
              className={`flex items-center gap-2 transition-all px-4 py-2 rounded-full font-sans border ${
                isLiked 
                  ? 'bg-blue-50 border-blue-300 text-blue-700' 
                  : 'border-transparent hover:border-blue-200 text-blue-600 hover:text-blue-700 hover:bg-blue-50'
              }`}
            >
                <span className="text-lg">{isLiked ? '👍' : '👍🏻'}</span>
                <span className="font-medium text-sm">أعجبتني النتيجة</span>
            </button>
            
            <button 
              onClick={onBest}
              className={`flex items-center gap-2 transition-all px-4 py-2 rounded-full font-sans border ${
                isBest 
                  ? 'bg-yellow-50 border-yellow-400 text-yellow-700 shadow-md' 
                  : 'border-transparent hover:border-yellow-300 text-yellow-600 hover:text-yellow-700 hover:bg-yellow-50'
              }`}
            >
                <span className="text-lg">{isBest ? '⭐' : '☆'}</span>
                <span className="font-medium text-sm">أفضل نتيجة</span>
            </button>
        </div>
      </div>
    </div>
  );
};

export default PoemCard;