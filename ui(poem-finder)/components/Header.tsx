import React from 'react';
import { Search, Menu, BookOpen } from 'lucide-react';

const Header: React.FC = () => {
  return (
    <header className="w-full py-5 px-4 md:px-12 flex items-center justify-between border-b border-heritage-gold/20 sticky top-0 bg-[#FDFBF7]/95 backdrop-blur-sm z-50 shadow-sm">
      {/* Right side: Logo and Title */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-heritage-brown rounded-lg flex items-center justify-center text-heritage-base shadow-md">
            <BookOpen size={24} />
        </div>
        <h1 className="text-2xl md:text-3xl font-bold tracking-tight text-heritage-brown">
          Qwafi.AI
        </h1>
      </div>

      {/* Center: Navigation (Hidden on mobile) */}
      <div className="hidden md:flex items-center gap-8 font-medium text-heritage-ink/80">
          <a href="#" className="hover:text-heritage-brown transition-colors border-b-2 border-transparent hover:border-heritage-gold py-1">الرئيسية</a>
          <a href="#" className="hover:text-heritage-brown transition-colors border-b-2 border-transparent hover:border-heritage-gold py-1">المجموعات</a>
          <a href="#" className="hover:text-heritage-brown transition-colors border-b-2 border-transparent hover:border-heritage-gold py-1">عن الموقع</a>
      </div>

      {/* Left side: Actions */}
      <div className="flex items-center gap-3">
        <button className="p-2 text-heritage-brown hover:bg-heritage-brown/5 rounded-full md:hidden">
          <Search size={22} />
        </button>
        
        <button className="hidden md:block px-5 py-2 text-heritage-brown hover:bg-heritage-brown/5 rounded-lg font-medium transition-colors">
          تسجيل الدخول
        </button>
        
        <button className="hidden md:flex items-center gap-2 px-6 py-2 bg-heritage-brown text-white rounded-lg font-bold hover:bg-heritage-brown/90 transition-colors shadow-md border border-transparent hover:border-heritage-gold/30">
          <span>إنشاء حساب</span>
        </button>

        <button className="md:hidden p-2 text-heritage-brown">
           <Menu size={24} />
        </button>
      </div>
    </header>
  );
};

export default Header;