import React from 'react';
import { MessageSquareQuote, Sparkles } from 'lucide-react';

interface RawAnswerCardProps {
  answer: string;
}

const RawAnswerCard: React.FC<RawAnswerCardProps> = ({ answer }) => {
  if (!answer) return null;

  return (
    <div className="bg-white border border-heritage-gold/20 rounded-2xl p-6 md:p-8 shadow-sm hover:shadow-lg transition-all duration-300 mb-8 relative overflow-hidden">
      {/* Decorative Icon */}
      <div className="absolute top-4 left-4 opacity-10">
        <MessageSquareQuote size={64} className="text-heritage-gold" />
      </div>

      <div className="relative z-10">
        <div className="flex items-center gap-3 mb-4 border-b border-heritage-gold/10 pb-4">
          <div className="p-2 bg-gradient-to-br from-heritage-gold/20 to-heritage-brown/10 rounded-full">
            <Sparkles size={20} className="text-heritage-brown" />
          </div>
          <h3 className="text-xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-heritage-brown to-heritage-gold font-poetry">
            إجابة الذكاء الاصطناعي
          </h3>
        </div>

        <div className="prose prose-lg max-w-none text-heritage-ink leading-relaxed font-sans whitespace-pre-wrap">
          {answer}
        </div>
        
        <div className="mt-4 text-xs text-heritage-ink/40 text-center">
          * هذه الإجابة مولدة بواسطة الذكاء الاصطناعي الغير مدرب على هذا النوع من الطلبات، رجاء انتظر اجابة Qwafi.AI لنتائج أفضل
        </div>
      </div>
    </div>
  );
};

export default RawAnswerCard;
