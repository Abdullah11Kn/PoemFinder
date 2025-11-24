import React from 'react';
import { BookOpen } from 'lucide-react';

interface HeaderProps {
  onLogoClick?: () => void;
  onAboutClick?: () => void;
}

const Header: React.FC<HeaderProps> = ({ onLogoClick, onAboutClick }) => {
  return (
    <header className="w-full py-5 px-4 md:px-12 flex items-center justify-between border-b border-heritage-gold/20 sticky top-0 bg-[#FDFBF7]/95 backdrop-blur-sm z-50 shadow-sm">
      {/* Right side: Logo and Title (Clickable) */}
      <button 
        onClick={onLogoClick}
        className="flex items-center gap-3 hover:opacity-80 transition-opacity group"
      >
        <div className="w-10 h-10 bg-heritage-brown rounded-lg flex items-center justify-center text-heritage-base shadow-md group-hover:shadow-lg transition-shadow">
            <BookOpen size={24} />
        </div>
        <h1 className="text-2xl md:text-3xl font-bold tracking-tight text-heritage-brown">
          Qwafi.AI
        </h1>
      </button>

      {/* Left side: About Button */}
      <div className="flex items-center gap-3">
        <button 
          onClick={onAboutClick}
          className="px-5 py-2 text-heritage-brown hover:bg-heritage-brown/5 rounded-lg font-medium transition-colors border border-heritage-gold/20 hover:border-heritage-gold"
        >
          عن الموقع
        </button>
      </div>
    </header>
  );
};

export default Header;