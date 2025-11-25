import React from 'react';
import { BookOpen } from 'lucide-react';

interface HeaderProps {
  onLogoClick?: () => void;
  onAboutClick?: () => void;
}

const Header: React.FC<HeaderProps> = ({ onLogoClick, onAboutClick }) => {
  return (
    <header className="w-full py-5 px-4 md:px-12 flex items-center justify-between border-b border-heritage-gold/20 sticky top-0 bg-[#FDFBF7]/95 backdrop-blur-sm z-50 shadow-sm transition-all duration-300">
      {/* Right side: Logo and Title (Clickable) */}
      <button 
        onClick={onLogoClick}
        className="flex items-center gap-3 hover:opacity-80 transition-opacity group"
      >
        <div className="w-10 h-10 bg-gradient-to-br from-heritage-brown to-heritage-accent rounded-lg flex items-center justify-center text-heritage-base shadow-md group-hover:shadow-lg transition-all duration-300 group-hover:scale-105">
            <BookOpen size={24} />
        </div>
        <h1 className="text-2xl md:text-3xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-heritage-brown to-heritage-accent">
          Qwafi.AI
        </h1>
      </button>

      {/* Left side: About Button */}
      <div className="flex items-center gap-3">
        <button 
          onClick={onAboutClick}
          className="px-6 py-2.5 text-heritage-brown bg-white hover:bg-gradient-to-r hover:from-heritage-brown hover:to-heritage-accent hover:text-white rounded-full font-bold transition-all duration-300 border border-heritage-gold/30 shadow-sm hover:shadow-md active:scale-95 flex items-center gap-2 group"
        >
          <span className="text-lg group-hover:animate-spin-slow">✨</span>
          <span>عن الموقع</span>
        </button>
      </div>
    </header>
  );
};

export default Header;