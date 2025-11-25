import React, { useState } from 'react';
import { ArrowRight, BookOpen, Code, Cpu, Database, Layers, AlertTriangle, Lightbulb, Globe } from 'lucide-react';

interface AboutPageProps {
  onBack: () => void;
}

type Language = 'ar' | 'en';

const content = {
  ar: {
    back: "العودة للبحث",
    title: "قصة",
    subtitle: "مشروع شخصي لاستكشاف حدود الذكاء الاصطناعي المحلي (Local LLMs) وتقنيات البحث الدلالي (Semantic Search) في خدمة الشعر العربي.",
    story: {
      title: "بداية الفكرة",
      p1: "المشروع بدأ من فكرة بسيطة: كنت أبغا اسوي شوي تجارب على النماذج المحلية اللي تتحمل على جهازك الشخصي وكل حوسبة الAI تتم على جهازك حسب قوته. شغّلت نموذجنا السعودي ALLaM:7b ومعه qwen3:8b كنماذج محليّة، وبدأت أقارن بينهم، مين يضبط أكثر في أي نوع من المهام.",
      p2: "بسرعة وصلت للمشكلة المعروفه: النماذج هذي تهلوس كثير لانها تشتغل بقدرات حوسبيه اقل بما انها على الجهاز الشخصي وليست على الكلاود ولأنها مجانيه ومفتوحة المصدر عكس النماذج التجارية، خصوصًا إذا سألتها عن أبيات معيّنة، مراجع، أو تفاصيل دقيقة.",
      p3: " هذا خلاني أفكر كيف أقدر أخلّيها \"أذكى\" في استخدام محدد، مو بإعادة تدريب النموذج من الصفر، لكن بتغيير طريقة الاستخدام نفسها."

    },
    solution: {
      title: "الحل: RAG (Retrieval-Augmented Generation)",
      p1: "من هنا جا مفهوم RAG بالنسبة لي: بدل ما أترك النموذج يخترع الإجابات، أخليه يشتغل فوق بيانات حقيقية مسترجعة من قاعدة معيّنة. يصير الـ LLM جزء واحد بس في بايبلاين أكبر:",
      list: [
        "يحلل السؤال ويستخرج النية والـ metadata،",
        "يرجّع عناصر مناسبة من Dataset",
        "بعدين يرتّب، يختصر، ويشرح النتائج."
      ],
      p2: "اخترت مجال الشعر العربي لأنه مو سهل تقنيًا: صرف مجاز ونحو وقوافي (مناسب لاختبار وين نقدر نوصل مع هذي النماذج الصغيرة). لقيت قاعدة بيانات تحتوي على قصائد عربية كثيرة وصار شكل المشروع كالتالي:",
      list2: [
        "Data pipeline فعلي،",
        "محرك بحث هجين (vector search & keyword search BM25)،",
        "وواجهة ويب تعرض نتائج الاسترجاع بطريقة جميلة وجذابة."
      ]
    },
    challenges: {
      title: "تحديات تقنية",
      intro: "وأنا أبني Qwafi.AI تعلمت كيف اسوي اشياء كثير مثل:",
      list: [
        "التعامل مع CSV ضخم باستخدام Polars بدل pandas عشان الأداء.",
        "تصميم schema للأبيات تشتغل كويس مع Vector Store ومع BM25.",
        "ضبط Embeddings حقّة BGE-M3 وتجربة طرق مختلفة لتقسيم النص (بيت / شطرين / مقطع) عشان المعنى ما يضيع — بس عملية الـ embedding والـ indexing ~1.4M بيت لحالها أخذت حوالي 14 ساعة كلها على جهازي."
      ]
    },
    tech: {
      title: "التقنيات المستخدمة",
      items: [
        { title: "RAG + Hybrid Search", desc: "مسار استرجاع يدمج بين Vector Search و BM25 Keyword Search، مع مقارنة أداء كل واحد لحاله قدّام المزيج الهجين." },
        { title: "Vector Search (BGE-M3)", desc: "Embeddings لأكثر من 1.4M بيت محفوظة في Vector Database، مع ضبط إعدادات الـ index للغة العربية." },
        { title: "BM25 Keyword Baseline", desc: "مستخدم كـ baseline كلاسيكي، يندمج مع Scores الـ Vectors في دالة ترتيب مخصصة." }
      ]
    },
    models: {
      title: "النماذج والواجهة",
      items: [
        { title: "Local LLMs via Ollama", desc: "تشغيل ALLaM:7b و qwen3:8b محلياً، مع تعديل الـ Prompts لتعمل كـ \"أداة\" وليس Chat مفتوح." },
        { title: "Python Backend", desc: "Flask-style API بسيط يربط بين فهم الاستعلام وطبقة الاسترجاع." },
        { title: "Frontend Stack", desc: "React 19 + TypeScript + Vite + Tailwind لتجربة مستخدم سلسة." }
      ]
    },
    design: {
      title: "تصميم الذكاء الاصطناعي",
      steps: [
        { title: "1. Query Parsing", desc: "أول طبقة تستخدم LLM صغير كـ Agent بسيط يفهم سؤال المستخدم ويستخرج: نوع الطلب، الجانب العاطفي، ومعلومات الشاعر/العصر.", note: "تعلمت هنا كيف أكتب Prompts صارمة، وكيف أتعامل مع الـ LLM كجزء من الـ Backend مو بس واجهة محادثة." },
        { title: "2. Hybrid Retrieval", desc: "الطبقة الثانية تجمع بين بحث الـ Embeddings (دلالي) وبحث BM25 (حرفي)، ثم تدمج النتائج وتعيد ترتيبها.", note: "الشغل هنا وضّح لي أن الأبيات القصيرة غير عن المستندات الطويلة، وأن الجذور العربية ممكن تفيد أو تخرب حسب الإعدادات." },
        { title: "3. كيف نجيب نتائج مضمونة؟", list: ["النموذج ما له حق يخترع شعراء أو مصادر؛ كل شيء لازم يرتبط بأبيات مسترجعة فعلًا.", "أي بيت يطلع للمستخدم جاي من الـ Dataset، مو من خيال النموذج.", "أسجّل الحالات اللي يسيء فيها الفهم، وأرجع أعدّل الـ Prompts والمنطق."] }
      ]
    },
    limitations: {
      title: "العيوب وحدود النظام",
      intro: "في النهاية، Qwafi.AI مشروع تعلّم قبل ما يكون منتج جاهز للاستخدام اليومي أو التجاري، وفيه شوية حدود واضحة:",
      items: [
        { title: "كل شيء شغّال محلياً", desc: "الاستهلاك عالي، والبناء الأولي (زي بناء الـ vector database) أخذ تقريبًا 14 ساعة بس على جهازي." },
        { title: "النموذج يمشي وراء الكلمة أحياناً", desc: "حتى مع RAG، لو بحثت عن \"رثاء\" ممكن يجيب بيت فيه كلمة رثاء بس مو قصيدة رثاء حقيقية. فهم المعنى باقي مو مثالي." },
        { title: "دقة النتائج 50–60٪", desc: "النموذج يجيب شيء \"معقول\" في حدود 50–60٪، والباقي إما بعيد عن الإحساس أو غير مفيد. لكنها نسبة ممتازة مقارنة بـ 1% لو كان يهلوس." },
        { title: "إجابة الذكاء الاصطناعي بدون RAG كارثة 😅", desc: "بدون استرجاع، 99% من الإجابات غلط وهلوسة وينسب أبيات لشعراء ما قالوها." }
      ],
      summary: "باختصار: المشروع يشتغل، يعطي نتائج حلوة أحيانًا، ويتصرف بغباء أحيانًا. لكن هذا بالضبط الهدف منه الآن: بيئة حقيقية للتعلم."
    },
    cta: "ابدأ رحلة البحث"
  },
  en: {
    back: "Back to Search",
    title: "Story of",
    subtitle: "Qwafi.AI is a personal project I built to experiment and learn about Local LLMs, RAG, and semantic search on Arabic poetry.",
    story: {
      title: "Project Story",
      p1: "The project started from a simple idea: I wanted to play with local models that you can run fully on your own machine, where all the AI computation happens locally depending on your hardware. I ran our Saudi model ALLaM:7b alongside qwen3:8b as local models, and started comparing them to see which one does better on which kind of task.",
      p2: "Very quickly I hit the usual wall: these models hallucinate a lot, especially when you ask for specific verses, references, or detailed facts. That made me think about how to make them “smarter” in how I use them—not by retraining the whole model from scratch, but by changing the way I use it."
    },
    solution: {
      title: "The Solution: RAG",
      p1: "That’s where RAG came in for me: instead of letting the model invent answers, I make it work on top of real data retrieved from a structured dataset. The LLM becomes just one component inside a bigger pipeline:",
      list: [
        "It analyzes the query and extracts intent and metadata,",
        "Fetches relevant items from a curated dataset,",
        "Then orders, summarizes, and explains the results."
      ],
      p2: "I chose Arabic poetry as the domain because it’s anything but easy technically: complex morphology, a lot of figurative language, and a weak direct link between the feeling and the exact words used. I found a public Arabic dataset, and that became the backbone for:",
      list2: [
        "A real data pipeline,",
        "A hybrid search engine,",
        "And a web UI that presents retrieval results in a clean, usable way."
      ]
    },
    challenges: {
      title: "Technical Challenges",
      intro: "While building Qwafi.AI I had to go beyond “YouTube tutorial level” and deal with things like:",
      list: [
        "Handling a huge CSV using Polars instead of pandas for performance.",
        "Designing a verse schema that works well with both a vector store and BM25.",
        "Tuning BGE-M3 embeddings and trying different chunking strategies (single verse / couplet / stanza) so the meaning doesn’t get lost — just the initial embedding + indexing pass for ~1.4M verses took about 14 hours end-to-end on my machine."
      ]
    },
    tech: {
      title: "Core Ideas",
      items: [
        { title: "RAG + Hybrid Search", desc: "A retrieval flow that combines vector search with BM25 keyword search, and compares each approach on its own vs. the hybrid mix, especially on short poetic texts." },
        { title: "Vector Search (BGE-M3)", desc: "Embeddings for 1.4M+ verses stored in a vector database, with tuned index settings and similarity metrics so it behaves better on Arabic." },
        { title: "BM25 Keyword Baseline", desc: "Used as a classic IR baseline, then combined with vector scores in a custom ranking function that balances semantic similarity with exact word overlap." }
      ]
    },
    models: {
      title: "Models & Inference",
      items: [
        { title: "Local LLMs via Ollama", desc: "Running ALLaM:7b and qwen3:8b locally, tweaking prompts and temperatures, and pushing the models to behave more like “tools” inside the system than just open-ended chatbots." },
        { title: "Backend & Data", desc: "A simple HTTP API that wires together: query understanding, retrieval, and feedback logging." },
        { title: "Frontend Stack", desc: "React 19 + TypeScript + Vite + Tailwind CSS focused on progressive result display and handling large results." }
      ]
    },
    design: {
      title: "AI System Design",
      steps: [
        { title: "1. Query Parsing", desc: "The first layer uses a small LLM as a simple agent to understand the user query. Its job is to extract intent, emotional tone, and metadata.", note: "This forced me to learn how to write strict, clear prompts, handle wrong or incomplete outputs, and treat the LLM as part of the backend, not just a chat UI." },
        { title: "2. Hybrid Retrieval", desc: "The second layer does the actual retrieval. It combines embedding-based search (semantic) and classic keyword search (BM25).", note: "Working on this exposed a bunch of things you don’t see in toy examples: short verses behave very differently from long documents, and Arabic roots can either help or completely mess things up." },
        { title: "3. Grounding & Trust", list: ["The model is not allowed to invent poets or sources; everything must be tied to retrieved verses.", "Every verse shown to the user comes from the dataset, not from the model’s imagination.", "I log cases where the model clearly misunderstands the query to iterate on prompts."] }
      ]
    },
    limitations: {
      title: "Limitations",
      intro: "At the end of the day, Qwafi.AI is a learning project, not a polished product, and it has some clear limitations:",
      items: [
        { title: "Everything runs locally", desc: "Most of the stack runs on one personal device. Resource usage is high, and the initial build took ~14 hours." },
        { title: "Model follows keyword over meaning", desc: "Even with RAG, searching for 'elegy' might return a verse containing the word 'elegy' but not actually being one." },
        { title: "Accuracy is around 50–60%", desc: "The model gives something “reasonable” in roughly 50–60% of cases. The rest is off in emotion or too literal." },
        { title: "Raw LLM without RAG is a disaster 😅", desc: "Without retrieval, 99% of answers are wrong, with hallucinations everywhere." }
      ],
      summary: "In short: the project works, gives nice results sometimes, and acts dumb other times 😄 But that’s exactly the point for now: a real environment to learn in."
    },
    cta: "Start Searching"
  }
};

const AboutPage: React.FC<AboutPageProps> = ({ onBack }) => {
  const [lang, setLang] = useState<Language>('ar');
  const t = content[lang];
  const isRtl = lang === 'ar';

  return (
    <div className={`min-h-screen bg-[#FDFBF7] animate-fade-in relative overflow-hidden font-sans ${isRtl ? 'text-right' : 'text-left'}`} dir={isRtl ? 'rtl' : 'ltr'}>
      {/* Background Pattern */}
      <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/arabesque.png')] opacity-5 pointer-events-none"></div>
      
      {/* Decorative Elements */}
      <div className={`absolute top-0 ${isRtl ? 'right-0 rounded-bl-full' : 'left-0 rounded-br-full'} w-64 h-64 bg-heritage-gold/10 blur-3xl -z-10`}></div>
      <div className={`absolute bottom-0 ${isRtl ? 'left-0 rounded-tr-full' : 'right-0 rounded-tl-full'} w-96 h-96 bg-heritage-brown/5 blur-3xl -z-10`}></div>

      <div className="container mx-auto px-4 py-12 md:py-20 relative z-10">
        
        {/* Header Section */}
        <div className="max-w-4xl mx-auto text-center mb-16 animate-slide-up">
            <div className="flex justify-between items-center mb-8">
                <button 
                    onClick={onBack}
                    className={`flex items-center gap-2 text-heritage-brown/60 hover:text-heritage-brown transition-colors group ${isRtl ? 'flex-row-reverse' : 'flex-row'}`}
                >
                    <span className="font-medium">{t.back}</span>
                    <ArrowRight size={20} className={`group-hover:-translate-x-1 transition-transform ${isRtl ? 'rotate-180' : ''}`} />
                </button>

                <button 
                    onClick={() => setLang(lang === 'ar' ? 'en' : 'ar')}
                    className="flex items-center gap-2 px-4 py-2 bg-white border border-heritage-gold/20 rounded-full text-heritage-brown hover:bg-heritage-brown hover:text-white transition-all shadow-sm hover:shadow-md"
                >
                    <Globe size={18} />
                    <span className="font-bold font-sans">{lang === 'ar' ? 'English' : 'عربي'}</span>
                </button>
            </div>

            <div className="inline-block p-4 bg-white rounded-2xl shadow-sm border border-heritage-gold/20 mb-6 rotate-3 hover:rotate-0 transition-transform duration-500">
                <BookOpen size={48} className="text-heritage-brown" />
            </div>
            
            <h1 className="text-4xl md:text-6xl font-bold text-heritage-brown mb-6 font-poetry leading-tight">
                {t.title} <span className="text-heritage-gold">Qwafi.AI</span>
            </h1>
            
            <p className="text-xl text-heritage-ink/70 max-w-3xl mx-auto leading-relaxed">
                {t.subtitle}
            </p>
        </div>

        {/* Main Content */}
        <div className="max-w-4xl mx-auto space-y-12">

            {/* The Story */}
            <section className="bg-white p-8 md:p-10 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-lg transition-all duration-300 animate-slide-up" style={{ animationDelay: '0.1s' }}>
                <div className="flex items-start gap-6">
                    <div className="hidden md:flex w-12 h-12 bg-heritage-gold/10 rounded-xl items-center justify-center text-heritage-brown shrink-0">
                        <Lightbulb size={24} />
                    </div>
                    <div>
                        <h2 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">{t.story.title}</h2>
                        <div className="text-heritage-ink/80 leading-relaxed space-y-4 text-lg">
                            <p>{t.story.p1}</p>
                            <p>{t.story.p2}</p>
                            <p>{t.story.p3}</p>
                        </div>
                    </div>
                </div>
            </section>

            {/* The Solution (RAG) */}
            <section className="bg-white p-8 md:p-10 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-lg transition-all duration-300 animate-slide-up" style={{ animationDelay: '0.2s' }}>
                <div className="flex items-start gap-6">
                    <div className="hidden md:flex w-12 h-12 bg-heritage-gold/10 rounded-xl items-center justify-center text-heritage-brown shrink-0">
                        <Database size={24} />
                    </div>
                    <div>
                        <h2 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">{t.solution.title}</h2>
                        <div className="text-heritage-ink/80 leading-relaxed space-y-4 text-lg">
                            <p>{t.solution.p1}</p>
                            <ul className={`list-disc list-inside space-y-2 marker:text-heritage-gold ${isRtl ? 'mr-4' : 'ml-4'}`}>
                                {t.solution.list.map((item, i) => <li key={i}>{item}</li>)}
                            </ul>
                            <p>{t.solution.p2}</p>
                            <ul className={`list-disc list-inside space-y-2 marker:text-heritage-gold ${isRtl ? 'mr-4' : 'ml-4'}`}>
                                {t.solution.list2.map((item, i) => <li key={i}>{item}</li>)}
                            </ul>
                        </div>
                    </div>
                </div>
            </section>

            {/* Technical Challenges */}
            <section className="bg-heritage-paper p-8 md:p-10 rounded-3xl border border-heritage-gold/20 shadow-inner animate-slide-up" style={{ animationDelay: '0.3s' }}>
                <h2 className="text-2xl font-bold text-heritage-brown mb-6 font-poetry flex items-center gap-3">
                    <Code size={24} />
                    {t.challenges.title}
                </h2>
                <div className="text-heritage-ink/80 leading-relaxed space-y-4 text-lg">
                    <p>{t.challenges.intro}</p>
                    <ul className="space-y-3">
                        {t.challenges.list.map((item, i) => (
                            <li key={i} className="flex items-start gap-3">
                                <span className="text-heritage-gold mt-1">✦</span>
                                <span>{item}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            </section>

            {/* Technologies Used */}
            <section className="grid md:grid-cols-2 gap-6 animate-slide-up" style={{ animationDelay: '0.4s' }}>
                <div className="bg-white p-6 rounded-2xl border border-heritage-gold/10 shadow-sm">
                    <h3 className="font-bold text-heritage-brown mb-3 flex items-center gap-2">
                        <Layers size={20} />
                        {t.tech.title}
                    </h3>
                    <ul className="text-sm text-heritage-ink/70 space-y-3 leading-relaxed">
                        {t.tech.items.map((item, i) => (
                            <li key={i}>
                                <strong className="text-heritage-brown block mb-1">{item.title}</strong>
                                {item.desc}
                            </li>
                        ))}
                    </ul>
                </div>

                <div className="bg-white p-6 rounded-2xl border border-heritage-gold/10 shadow-sm">
                    <h3 className="font-bold text-heritage-brown mb-3 flex items-center gap-2">
                        <Cpu size={20} />
                        {t.models.title}
                    </h3>
                    <ul className="text-sm text-heritage-ink/70 space-y-3 leading-relaxed">
                        {t.models.items.map((item, i) => (
                            <li key={i}>
                                <strong className="text-heritage-brown block mb-1">{item.title}</strong>
                                {item.desc}
                            </li>
                        ))}
                    </ul>
                </div>
            </section>

            {/* AI Design Pipeline */}
            <section className="bg-white p-8 md:p-10 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-lg transition-all duration-300 animate-slide-up" style={{ animationDelay: '0.5s' }}>
                <h2 className="text-2xl font-bold text-heritage-brown mb-6 font-poetry">{t.design.title}</h2>
                <div className="space-y-8">
                    {t.design.steps.map((step, i) => (
                        <div key={i}>
                            <h3 className="text-lg font-bold text-heritage-brown mb-2">{step.title}</h3>
                            {step.desc && <p className="text-heritage-ink/80 leading-relaxed mb-2">{step.desc}</p>}
                            {step.note && (
                                <p className="text-sm text-heritage-ink/60 bg-heritage-gold/5 p-3 rounded-lg border border-heritage-gold/10">
                                    {step.note}
                                </p>
                            )}
                            {step.list && (
                                <ul className={`list-disc list-inside space-y-2 text-heritage-ink/80 ${isRtl ? 'mr-4' : 'ml-4'}`}>
                                    {step.list.map((li, j) => <li key={j}>{li}</li>)}
                                </ul>
                            )}
                        </div>
                    ))}
                </div>
            </section>

            {/* Limitations */}
            <section className="bg-heritage-paper p-8 md:p-10 rounded-3xl border border-heritage-gold/20 shadow-inner animate-slide-up" style={{ animationDelay: '0.6s' }}>
                <h2 className="text-2xl font-bold text-heritage-brown mb-6 font-poetry flex items-center gap-3">
                    <AlertTriangle size={24} className="text-heritage-gold" />
                    {t.limitations.title}
                </h2>
                <div className="text-heritage-ink/80 leading-relaxed space-y-6 text-lg">
                    <p>{t.limitations.intro}</p>
                    
                    <ul className="space-y-4">
                        {t.limitations.items.map((item, i) => (
                            <li key={i}>
                                <strong className="text-heritage-brown block mb-1">{item.title}</strong>
                                {item.desc}
                            </li>
                        ))}
                    </ul>

                    <div className="pt-6 border-t border-heritage-gold/20 mt-6">
                        <p className="font-bold text-heritage-brown">{t.limitations.summary}</p>
                    </div>
                </div>
            </section>

        </div>

        {/* Footer CTA */}
        <div className="text-center animate-fade-in mt-16" style={{ animationDelay: '0.7s' }}>
            <button 
                onClick={onBack}
                className="px-10 py-4 bg-heritage-brown text-white rounded-full font-bold text-lg hover:bg-heritage-brown/90 transition-all shadow-lg hover:shadow-xl active:scale-95"
            >
                {t.cta}
            </button>
        </div>

      </div>
    </div>
  );
};

export default AboutPage;
