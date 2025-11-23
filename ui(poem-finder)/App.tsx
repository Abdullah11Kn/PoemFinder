import React, { useState } from 'react';
import Header from './components/Header';
import PoemCard from './components/PoemCard';
import { searchPoems } from './services/geminiService';
import { Poem, SearchState } from './types';
import { Search, Loader2, Sparkles } from 'lucide-react';

const App: React.FC = () => {
  const [state, setState] = useState<SearchState>({
    query: '',
    results: [],
    loading: false,
    searched: false,
    error: null
  });

  const [selectedModel, setSelectedModel] = useState<string>("iKhalid/ALLaM:7b");

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!state.query.trim()) return;

    setState(prev => ({ ...prev, loading: true, searched: true, error: null, results: [] }));

    try {
      const poems = await searchPoems(state.query, selectedModel);
      setState(prev => ({
        ...prev,
        loading: false,
        results: poems
      }));
    } catch (err: any) {
      setState(prev => ({
        ...prev,
        loading: false,
        error: err.message || "حدث خطأ غير متوقع"
      }));
    }
  };

  return (
    <div className="min-h-screen font-sans text-heritage-ink flex flex-col">
      <Header />

      <main className="flex-grow container mx-auto px-4 pb-20">
        {/* Search Section - Changes layout based on search state */}
        <div className={`transition-all duration-700 ease-in-out flex flex-col items-center justify-center relative
          ${state.searched ? 'py-12' : 'py-32 md:py-48 min-h-[70vh]'}
        `}>
          
          {!state.searched && (
            <div className="mb-10 text-center animate-fade-in max-w-3xl">
                <div className="flex justify-center mb-6">
                   <div className="p-5 bg-heritage-base border border-heritage-gold/30 rounded-full shadow-sm text-heritage-brown">
                     <Sparkles size={40} strokeWidth={1.5} />
                   </div>
                </div>
                <h1 className="text-4xl md:text-6xl font-bold mb-6 tracking-tight text-heritage-brown">
                    Qwafi.AI
                </h1>
                <p className="text-xl md:text-2xl text-heritage-ink/60 leading-relaxed">
                    اكتب موضوعاً، شطراً، أو شعوراً، ودع الذكاء الاصطناعي يغوص في بحور الأدب ليأتيك بالدرر.
                </p>
            </div>
          )}

          <form onSubmit={handleSearch} className="w-full max-w-3xl relative group z-10 flex flex-col gap-4">
            
            {/* Model Selector */}
            <div className="flex justify-center">
                <div className="inline-flex bg-white/80 backdrop-blur-sm border border-heritage-gold/20 rounded-full p-1 shadow-sm">
                    <button
                        type="button"
                        onClick={() => setSelectedModel("iKhalid/ALLaM:7b")}
                        className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                            selectedModel === "iKhalid/ALLaM:7b" 
                            ? "bg-heritage-brown text-white shadow-sm" 
                            : "text-heritage-ink/60 hover:text-heritage-brown"
                        }`}
                    >
                        🤖 علاّم (ALLaM)
                    </button>
                    <button
                        type="button"
                        onClick={() => setSelectedModel("qwen3:8b")}
                        className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                            selectedModel === "qwen3:8b" 
                            ? "bg-heritage-brown text-white shadow-sm" 
                            : "text-heritage-ink/60 hover:text-heritage-brown"
                        }`}
                    >
                        🧠 Qwen
                    </button>
                    <button
                        type="button"
                        onClick={() => setSelectedModel("gpt-oss:120b-cloud")}
                        className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                            selectedModel === "gpt-oss:120b-cloud" 
                            ? "bg-heritage-brown text-white shadow-sm" 
                            : "text-heritage-ink/60 hover:text-heritage-brown"
                        }`}
                    >
                        ☁️ GPT-OSS (Cloud)
                    </button>
                </div>
            </div>

            <div className="relative shadow-lg rounded-full transition-shadow duration-300 group-hover:shadow-xl">
                <input
                type="text"
                value={state.query}
                onChange={(e) => setState(prev => ({ ...prev, query: e.target.value }))}
                placeholder="ابحث عن: الفخر، الرثاء، المتنبي، أو شطر بيت..."
                className="w-full py-5 pr-16 pl-6 text-lg md:text-xl bg-white border-2 border-heritage-gold/20 rounded-full focus:outline-none focus:border-heritage-gold focus:ring-4 focus:ring-heritage-gold/10 transition-all placeholder:text-heritage-ink/30 text-heritage-ink"
                />
                
                <div className="absolute inset-y-0 right-2 flex items-center pr-2">
                     <Search className="text-heritage-gold w-6 h-6" />
                </div>

                <div className="absolute inset-y-0 left-2 flex items-center">
                    <button 
                        type="submit"
                        disabled={state.loading || !state.query.trim()}
                        className="bg-heritage-brown text-white p-3 rounded-full hover:bg-heritage-brown/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-md"
                    >
                        {state.loading ? (
                            <Loader2 className="animate-spin" size={24} />
                        ) : (
                            <span className="font-bold px-2">بحث</span>
                        )}
                    </button>
                </div>
            </div>
          </form>
        </div>

        {/* Results Section */}
        {state.searched && !state.loading && (
            <div className="max-w-4xl mx-auto transition-opacity duration-500 opacity-100 animate-fade-in-up">
                {state.error ? (
                    <div className="text-center py-12 bg-red-50 rounded-2xl border border-red-100">
                        <p className="text-red-800 text-lg font-medium">{state.error}</p>
                    </div>
                ) : state.results.length > 0 ? (
                    <div className="space-y-8">
                        <div className="flex items-center gap-4 mb-8 px-2">
                           <div className="h-px bg-heritage-gold/20 flex-grow"></div>
                           <span className="text-heritage-brown/70 font-medium bg-heritage-gold/10 px-4 py-1 rounded-full text-sm border border-heritage-gold/10">
                             تم العثور على {state.results.length} قصائد
                           </span>
                           <div className="h-px bg-heritage-gold/20 flex-grow"></div>
                        </div>
                        
                        {state.results.map((poem, index) => (
                            <PoemCard key={index} poem={poem} index={index} />
                        ))}
                    </div>
                ) : (
                    <div className="text-center py-24 bg-heritage-paper rounded-3xl border border-dashed border-heritage-gold/30">
                        <Sparkles className="mx-auto h-12 w-12 text-heritage-gold/50 mb-4" />
                        <h3 className="text-2xl font-bold text-heritage-brown mb-2">لم نعثر على قصائد مطابقة</h3>
                        <p className="text-heritage-ink/50">حاول البحث بكلمات مختلفة أو عن موضوع أوسع.</p>
                    </div>
                )}
            </div>
        )}
      </main>
      
      <footer className="border-t border-heritage-gold/10 py-8 bg-heritage-paper mt-auto">
        <div className="container mx-auto px-4 text-center">
            <div className="flex justify-center items-center gap-2 text-heritage-brown font-bold text-lg mb-2 font-poetry">
                 باحث القوافي
            </div>
            <p className="text-heritage-ink/40 text-sm">
                جميع الحقوق محفوظة © {new Date().getFullYear()}
            </p>
        </div>
      </footer>
    </div>
  );
};

export default App;