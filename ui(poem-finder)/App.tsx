import React, { useState } from 'react';
import Header from './components/Header';
import PoemCard from './components/PoemCard';
import { searchPoems, getRawAnswer, sendFeedback } from './services/geminiService';
import { Poem, SearchState } from './types';
import { Search, Loader2, Sparkles, X, Linkedin, Info } from 'lucide-react';
import RawAnswerCard from './components/RawAnswerCard';
import AboutPage from './components/AboutPage';

const App: React.FC = () => {
  const [state, setState] = useState<SearchState>({
    query: '',
    results: [],
    loading: false,
    searched: false,
    error: null
  });

  const [selectedModel, setSelectedModel] = useState<string>("iKhalid/ALLaM:7b");
  const [bestResultIndex, setBestResultIndex] = useState<number | null>(null);
  const [likedResults, setLikedResults] = useState<Set<number>>(new Set());
  const [showBadModal, setShowBadModal] = useState(false);
  const [badFeedbackText, setBadFeedbackText] = useState('');
  // const [showAboutModal, setShowAboutModal] = useState(false); // Removed in favor of page
  const [currentPage, setCurrentPage] = useState<'home' | 'about'>('home');
  const [showModelInfo, setShowModelInfo] = useState<string | null>(null);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!state.query.trim()) return;

    // Reset state
    setState(prev => ({ ...prev, loading: true, searched: true, error: null, results: [], rawAnswer: undefined }));
    setBestResultIndex(null);
    setLikedResults(new Set());

    try {
      // Phase 1: Get raw answer first (fast ~5-10s)
      const rawAnswerPromise = getRawAnswer(state.query, selectedModel);
      
      // Phase 2: Full search (slow ~30-60s) - start in parallel
      const poemsPromise = searchPoems(state.query, selectedModel);
      
      // Show raw answer as soon as it arrives
      const rawAnswer = await rawAnswerPromise;
      setState(prev => ({
        ...prev,
        rawAnswer: rawAnswer
      }));
      
      // Wait for full search results
      const { poems, interactionId } = await poemsPromise;
      setState(prev => ({
        ...prev,
        loading: false,
        results: poems,
        interactionId: interactionId
      }));
      
    } catch (err: any) {
      setState(prev => ({
        ...prev,
        loading: false,
        error: err.message || "حدث خطأ غير متوقع"
      }));
    }
  };

  const handleBestResult = async (index: number) => {
    if (bestResultIndex === index) {
      // Unselect
      setBestResultIndex(null);
    } else {
      // Select and send feedback
      setBestResultIndex(index);
      
      if (state.interactionId) {
        const poemId = state.results[index].title; // Use title as ID
        await sendFeedback(state.interactionId, 'best', poemId);
      }
    }
  };

  const handleLikeResult = async (index: number) => {
    const wasLiked = likedResults.has(index);
    
    setLikedResults(prev => {
      const newSet = new Set(prev);
      if (newSet.has(index)) {
        newSet.delete(index);
      } else {
        newSet.add(index);
      }
      return newSet;
    });
    
    // Send feedback only when liking (not unliking)
    if (!wasLiked && state.interactionId) {
      const poemId = state.results[index].title;
      await sendFeedback(state.interactionId, 'like', poemId);
    }
  };
  
  const handleCopy = async (index: number) => {
    if (state.interactionId) {
      const poemId = state.results[index].title;
      await sendFeedback(state.interactionId, 'copy', poemId);
    }
  };
  
  const handleAllBad = () => {
    setShowBadModal(true);
  };
  
  const submitBadFeedback = async () => {
    if (state.interactionId) {
      await sendFeedback(state.interactionId, 'all_bad', undefined, badFeedbackText);
      setShowBadModal(false);
      setBadFeedbackText('');
      alert('شكراً لملاحظاتك! سنعمل على تحسين النتائج.');
    }
  };
  
  const handleLogoClick = () => {
    // Reset to landing page
    setState({
      query: '',
      results: [],
      loading: false,
      searched: false,
      error: null
    });
    setBestResultIndex(null);
    setLikedResults(new Set());
  };
  
  const handleAboutClick = () => {
    setCurrentPage('about');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleBackToHome = () => {
    setCurrentPage('home');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  // Render About Page
  if (currentPage === 'about') {
    return <AboutPage onBack={handleBackToHome} />;
  }

  return (
    <div className="min-h-screen font-sans text-heritage-ink flex flex-col animate-fade-in">
      <Header onLogoClick={handleLogoClick} onAboutClick={handleAboutClick} />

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
            {/* Model Selector */}
            <div className="flex justify-center relative">
                <div className="inline-flex bg-white/80 backdrop-blur-sm border border-heritage-gold/20 rounded-full p-1 shadow-sm relative z-20">
                    
                    {/* ALLaM Button */}
                    <div className="relative group/model">
                        <button
                            type="button"
                            onClick={() => setSelectedModel("iKhalid/ALLaM:7b")}
                            className={`flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                                selectedModel === "iKhalid/ALLaM:7b" 
                                ? "bg-gradient-to-r from-heritage-brown to-heritage-accent text-white shadow-md" 
                                : "text-heritage-ink/60 hover:text-heritage-brown hover:bg-heritage-gold/5"
                            }`}
                        >
                            <span>🤖 علاّم (ALLaM)</span>
                            <div 
                                onClick={(e) => {
                                    e.stopPropagation();
                                    setShowModelInfo(showModelInfo === "allam" ? null : "allam");
                                }}
                                className={`p-0.5 rounded-full hover:bg-white/20 transition-colors ${selectedModel === "iKhalid/ALLaM:7b" ? "text-white/80" : "text-heritage-ink/40"}`}
                            >
                                <Info size={14} />
                            </div>
                        </button>
                        
                        {/* Info Tooltip for ALLaM */}
                        {showModelInfo === "allam" && (
                            <div className="absolute top-full mt-3 left-1/2 -translate-x-1/2 w-64 bg-white rounded-xl shadow-xl border border-heritage-gold/20 p-4 text-center z-30 animate-scale-in">
                                <div className="absolute -top-2 left-1/2 -translate-x-1/2 w-4 h-4 bg-white border-t border-l border-heritage-gold/20 rotate-45"></div>
                                <h4 className="font-bold text-heritage-brown mb-1">علاّم (ALLaM:7b)</h4>
                                <p className="text-xs text-heritage-ink/70 leading-relaxed">
                                    نموذج لغوي سعودي متطور تم تدريبه باللغه العربية بواسطة الهيئة السعودية للبيانات والذكاء الاصطناعي (سدايا). يتميز بفهم عميق للثقافة والشعر العربي.
                                </p>
                            </div>
                        )}
                    </div>

                    {/* Qwen Button */}
                    <div className="relative group/model">
                        <button
                            type="button"
                            onClick={() => setSelectedModel("qwen3:8b")}
                            className={`flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                                selectedModel === "qwen3:8b" 
                                ? "bg-gradient-to-r from-heritage-brown to-heritage-accent text-white shadow-md" 
                                : "text-heritage-ink/60 hover:text-heritage-brown hover:bg-heritage-gold/5"
                            }`}
                        >
                            <span>🧠 Qwen3</span>
                            <div 
                                onClick={(e) => {
                                    e.stopPropagation();
                                    setShowModelInfo(showModelInfo === "qwen" ? null : "qwen");
                                }}
                                className={`p-0.5 rounded-full hover:bg-white/20 transition-colors ${selectedModel === "qwen3:8b" ? "text-white/80" : "text-heritage-ink/40"}`}
                            >
                                <Info size={14} />
                            </div>
                        </button>

                        {/* Info Tooltip for Qwen */}
                        {showModelInfo === "qwen" && (
                            <div className="absolute top-full mt-3 left-1/2 -translate-x-1/2 w-64 bg-white rounded-xl shadow-xl border border-heritage-gold/20 p-4 text-center z-30 animate-scale-in">
                                <div className="absolute -top-2 left-1/2 -translate-x-1/2 w-4 h-4 bg-white border-t border-l border-heritage-gold/20 rotate-45"></div>
                                <h4 className="font-bold text-heritage-brown mb-1">Qwen3:8b</h4>
                                <p className="text-xs text-heritage-ink/70 leading-relaxed">
                                    نموذج عالمي قوي من شركة Alibaba، يتميز بأداء عالي في الفهم والتحليل المنطقي، ويدعم العربية بشكل ممتاز.
                                </p>
                            </div>
                        )}
                    </div>

                </div>
                
                {/* Click outside listener to close tooltips */}
                {showModelInfo && (
                    <div className="fixed inset-0 z-10" onClick={() => setShowModelInfo(null)}></div>
                )}
            </div>

            <div className="relative shadow-lg rounded-full transition-all duration-300 group-hover:shadow-xl animate-scale-in group-hover:-translate-y-1">
                <input
                type="text"
                value={state.query}
                onChange={(e) => setState(prev => ({ ...prev, query: e.target.value }))}
                placeholder="ابحث عن: الفخر، الرثاء، المتنبي، أو شطر بيت..."
                className="w-full py-5 pr-16 pl-6 text-lg md:text-xl bg-white border-2 border-heritage-gold/20 rounded-full focus:outline-none focus:border-heritage-gold focus:ring-4 focus:ring-heritage-gold/10 transition-all placeholder:text-heritage-ink/30 text-heritage-ink"
                />
                
                <div className="absolute inset-y-0 right-2 flex items-center pr-2 pointer-events-none">
                     <Search className="text-heritage-gold w-6 h-6" />
                </div>

                <div className="absolute inset-y-0 left-2 hidden md:flex items-center">
                    <button 
                        type="submit"
                        disabled={state.loading || !state.query.trim()}
                                                className="bg-gradient-to-r from-heritage-brown to-heritage-accent hover:from-heritage-gold hover:to-heritage-brown text-white p-3 rounded-full disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md hover:shadow-lg active:scale-95 flex items-center gap-2"
                    >
                        {state.loading ? (
                            <Loader2 className="animate-spin" size={24} />
                        ) : (
                            <>
                                <span className="font-bold">بحث</span>
                                <Search size={18} className="text-white/90" />
                            </>
                        )}
                    </button>
                </div>
            </div>

            {/* Mobile Search Button */}
            <button 
                type="submit"
                disabled={state.loading || !state.query.trim()}
                className="md:hidden w-full bg-gradient-to-r from-heritage-brown to-heritage-accent hover:from-heritage-gold hover:to-heritage-brown text-white p-4 rounded-full shadow-lg font-bold text-lg mt-2 flex items-center justify-center gap-2 transition-all active:scale-95 animate-slide-up"
            >
                {state.loading ? (
                    <Loader2 className="animate-spin" size={24} />
                ) : (
                    <>
                        <Search size={20} />
                        <span>بحث</span>
                    </>
                )}
            </button>

          </form>
        </div>

        {/* Results Section */}
        {state.searched && (
            <div className="max-w-4xl mx-auto transition-opacity duration-500 opacity-100 animate-fade-in-up">
                {/* 1. Waiting for Raw Answer State */}
                {state.loading && !state.rawAnswer && (
                    <div className="flex flex-col items-center justify-center py-20 animate-fade-in text-center">
                        <div className="relative mb-6">
                            <div className="absolute inset-0 bg-heritage-gold/20 rounded-full animate-ping"></div>
                            <div className="relative bg-white p-4 rounded-full border border-heritage-gold/30 shadow-sm">
                                <Loader2 className="animate-spin text-heritage-brown" size={32} />
                            </div>
                        </div>
                        <h3 className="text-xl font-bold text-heritage-brown mb-2">جاري الاتصال بالنموذج اللغوي...</h3>
                        <p className="text-heritage-ink/60 max-w-md">
                            ننتظر الإجابة الأولية من النموذج. قد تستغرق بضع ثوانٍ حسب سرعة جهازك.
                        </p>
                    </div>
                )}

                {/* 2. Raw Answer Received (Waiting for RAG) */}
                {state.rawAnswer && (
                    <div className="animate-slide-up">
                        {/* Context Banner */}
                        {state.loading && (
                            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 mb-6 flex items-start gap-3 animate-fade-in">
                                <div className="p-2 bg-amber-100 rounded-full text-amber-700 shrink-0">
                                    <Info size={18} />
                                </div>
                                <div>
                                    <h4 className="font-bold text-amber-800 mb-1">هذه إجابة أولية (Raw Output)</h4>
                                    <p className="text-sm text-amber-700/80 leading-relaxed">
                                        هذا ما يعتقده النموذج قبل البحث في المصادر. قد يحتوي على معلومات غير دقيقة أو "هلوسة".
                                        <br />
                                        <span className="font-bold">جاري الآن البحث في المصادر الموثوقة لتصحيح النتائج...</span>
                                    </p>
                                </div>
                            </div>
                        )}

                        <RawAnswerCard answer={state.rawAnswer} />
                    </div>
                )}
                
                {/* 3. Loading Indicator for RAG Search (Progress) */}
                {state.loading && state.rawAnswer && (
                    <div className="mt-8 bg-white border border-heritage-gold/20 rounded-2xl p-6 shadow-sm animate-pulse">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-heritage-gold/10 rounded-full">
                                <Sparkles className="animate-spin-slow text-heritage-gold" size={24} />
                            </div>
                            <div className="flex-1 space-y-2">
                                <div className="flex justify-between items-center">
                                    <span className="font-bold text-heritage-brown">Qwafi.AI يبحث عن القصائد...</span>
                                    <span className="text-xs text-heritage-ink/40">جاري المعالجة</span>
                                </div>
                                <div className="h-2 bg-heritage-gold/10 rounded-full overflow-hidden">
                                    <div className="h-full bg-heritage-gold/60 w-2/3 animate-progress-indeterminate rounded-full"></div>
                                </div>
                                <p className="text-sm text-heritage-ink/50">
                                    نقوم الآن بمطابقة إجابة النموذج مع أكثر من 1.4 مليون بيت شعر لضمان الدقة.
                                </p>
                            </div>
                        </div>
                    </div>
                )}
                
                {!state.loading && (
                <>
                {state.error ? (
                    <div className="text-center py-12 bg-red-50 rounded-2xl border border-red-100">
                        <p className="text-red-800 text-lg font-medium">{state.error}</p>
                    </div>
                ) : state.results.length > 0 ? (
                    <div className="space-y-8 animate-slide-up">


                        <div className="flex items-center gap-4 mb-8 px-2">
                           <div className="h-px bg-heritage-gold/20 flex-grow"></div>
                           <span className="text-heritage-brown/70 font-medium bg-heritage-gold/10 px-4 py-1 rounded-full text-sm border border-heritage-gold/10">
                             تم العثور على {state.results.length} قصائد
                           </span>
                           <div className="h-px bg-heritage-gold/20 flex-grow"></div>
                        </div>
                        
                        {/* Qwafi.AI Results Separator */}
                        <div className="flex items-center gap-4 my-12 px-2">
                           <div className="h-px bg-gradient-to-r from-transparent via-heritage-gold/40 to-transparent flex-grow"></div>
                           <div className="flex items-center gap-3 bg-gradient-to-r from-heritage-brown to-heritage-gold text-white px-6 py-3 rounded-full shadow-md">
                             <Sparkles size={20} className="animate-pulse" />
                             <span className="font-bold text-sm md:text-base">نتائج Qwafi.AI</span>
                             <Sparkles size={20} className="animate-pulse" />
                           </div>
                           <div className="h-px bg-gradient-to-r from-transparent via-heritage-gold/40 to-transparent flex-grow"></div>
                        </div>
                        
                        {state.results.map((poem, index) => (
                            <PoemCard 
                                key={index} 
                                poem={poem} 
                                index={index}
                                isBest={bestResultIndex === index}
                                isLiked={likedResults.has(index)}
                                onBest={() => handleBestResult(index)}
                                onLike={() => handleLikeResult(index)}
                                onCopy={() => handleCopy(index)}
                            />
                        ))}
                        
                        {/* Feedback Section */}
                        <div className="mt-12 pt-8 border-t border-heritage-gold/20">
                            <p className="text-center text-heritage-ink/60 mb-4 font-medium">كيف كانت النتائج؟</p>
                            <div className="flex justify-center gap-4 flex-wrap">
                                <button
                                    onClick={handleAllBad}
                                    className="flex items-center gap-2 px-6 py-3 bg-red-50 hover:bg-red-100 border border-red-200 text-red-700 rounded-full transition-all font-medium shadow-sm hover:shadow"
                                >
                                    <span className="text-xl">😞</span>
                                    <span>جميع النتائج سيئة</span>
                                </button>
                            </div>
                        </div>
                    </div>
                ) : (
                    <div className="text-center py-24 bg-heritage-paper rounded-3xl border border-dashed border-heritage-gold/30 animate-fade-in">
                        <Sparkles className="mx-auto h-12 w-12 text-heritage-gold/50 mb-4" />
                        <h3 className="text-2xl font-bold text-heritage-brown mb-2">لم نعثر على قصائد مطابقة</h3>
                        <p className="text-heritage-ink/50">حاول البحث بكلمات مختلفة أو عن موضوع أوسع.</p>
                    </div>
                )}
                </>
                )}
            </div>
        )}
      </main>
      
      <footer className="border-t border-heritage-gold/10 py-8 bg-heritage-paper mt-auto relative overflow-hidden">
        <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/arabesque.png')] opacity-5 pointer-events-none"></div>
        <div className="container mx-auto px-4 flex flex-col items-center gap-4 relative z-10">
            
            <div className="flex items-center gap-6">
                <a 
                    href="https://www.linkedin.com/in/abdullah-alshahrani-a2705a21a/" 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="group flex items-center gap-2 px-3 py-2 bg-white border border-heritage-gold/20 rounded-full text-heritage-brown hover:bg-heritage-brown hover:text-white transition-all duration-300 shadow-sm hover:shadow-md"
                >
                    <Linkedin size={20} className="group-hover:scale-110 transition-transform" />
                </a>
            </div>

            <p className="text-heritage-ink/40 text-sm font-medium">
                جميع الحقوق محفوظه لـ عبدالله الشهراني © {new Date().getFullYear()}
            </p>
        </div>
      </footer>
      
      {/* Feedback Modal */}
      {showBadModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl relative">
            <button
              onClick={() => {
                setShowBadModal(false);
                setBadFeedbackText('');
              }}
              className="absolute top-4 right-4 p-2 hover:bg-gray-100 rounded-full transition-colors"
            >
              <X size={20} className="text-gray-600" />
            </button>
            
            <h3 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">
              ساعدنا في التحسين
            </h3>
            
            <p className="text-heritage-ink/70 mb-4 font-sans">
              ما الذي كنت تبحث عنه؟ تفاصيل أكثر ستساعدنا على تحس ين النتائج:
            </p>
            
            <textarea
              value={badFeedbackText}
              onChange={(e) => setBadFeedbackText(e.target.value)}
              className="w-full border-2 border-heritage-gold/20 rounded-lg p-4 min-h-32 focus:outline-none focus:border-heritage-gold resize-none font-sans"
              placeholder="مثلاً: كنت أبحث عن قصيدة حزينة للمتنبي..."
              dir="rtl"
            />
            
            <div className="flex gap-3 mt-4">
              <button
                onClick={submitBadFeedback}
                className="flex-1 bg-heritage-brown text-white py-3 rounded-full font-semibold hover:bg-heritage-brown/90 transition-colors shadow-md"
                disabled={!badFeedbackText.trim()}
              >
                إرسال الملاحظات
              </button>
              <button
                onClick={() => {
                  setShowBadModal(false);
                  setBadFeedbackText('');
                }}
                className="px-6 py-3 border border-gray-300 rounded-full font-semibold hover:bg-gray-50 transition-colors"
              >
                إلغاء
              </button>
            </div>
          </div>
        </div>
      )}
      
      {/* About Modal Removed - Replaced by AboutPage */}
    </div>
  );
};

export default App;