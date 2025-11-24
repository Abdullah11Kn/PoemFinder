import React from 'react';
import { Sparkles, Search, ArrowRight, BookOpen, Code, Heart } from 'lucide-react';

interface AboutPageProps {
  onBack: () => void;
}

const AboutPage: React.FC<AboutPageProps> = ({ onBack }) => {
  return (
    <div className="min-h-screen bg-[#FDFBF7] animate-fade-in relative overflow-hidden">
      {/* Background Pattern */}
      <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/arabesque.png')] opacity-5 pointer-events-none"></div>
      
      {/* Decorative Elements */}
      <div className="absolute top-0 right-0 w-64 h-64 bg-heritage-gold/10 rounded-bl-full blur-3xl -z-10"></div>
      <div className="absolute bottom-0 left-0 w-96 h-96 bg-heritage-brown/5 rounded-tr-full blur-3xl -z-10"></div>

      <div className="container mx-auto px-4 py-12 md:py-20 relative z-10">
        
        {/* Header Section */}
        <div className="max-w-4xl mx-auto text-center mb-16 animate-slide-up">
            <button 
                onClick={onBack}
                className="mb-8 flex items-center gap-2 text-heritage-brown/60 hover:text-heritage-brown transition-colors group mx-auto md:mx-0"
            >
                <ArrowRight size={20} className="group-hover:-translate-x-1 transition-transform" />
                <span className="font-medium">العودة للبحث</span>
            </button>

            <div className="inline-block p-4 bg-white rounded-2xl shadow-sm border border-heritage-gold/20 mb-6 rotate-3 hover:rotate-0 transition-transform duration-500">
                <BookOpen size={48} className="text-heritage-brown" />
            </div>
            
            <h1 className="text-4xl md:text-6xl font-bold text-heritage-brown mb-6 font-poetry leading-tight">
                حيث يلتقي <span className="text-heritage-gold">عبق التراث</span><br />
                بذكاء المستقبل
            </h1>
            
            <p className="text-xl text-heritage-ink/70 max-w-2xl mx-auto leading-relaxed">
                <strong className="text-heritage-brown">Qwafi.AI</strong> هو محرك بحث ذكي يعيد اكتشاف الشعر العربي، يجمع بين دقة التكنولوجيا وبلاغة اللغة.
            </p>
        </div>

        {/* Content Grid */}
        <div className="max-w-5xl mx-auto grid md:grid-cols-2 gap-8 mb-20">
            
            {/* Mission Card */}
            <div className="bg-white p-8 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-xl transition-all duration-300 group animate-slide-up" style={{ animationDelay: '0.1s' }}>
                <div className="w-14 h-14 bg-heritage-gold/10 rounded-2xl flex items-center justify-center text-heritage-brown mb-6 group-hover:scale-110 transition-transform">
                    <Sparkles size={28} />
                </div>
                <h3 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">بحث دلالي عميق</h3>
                <p className="text-heritage-ink/70 leading-relaxed">
                    لا نبحث فقط عن الكلمات، بل نفهم المعنى والمشاعر. اكتب "حزن المتنبي على جدته" وسيفهم المحرك ما تقصد بدقة، متجاوزاً البحث الحرفي التقليدي.
                </p>
            </div>

            {/* Library Card */}
            <div className="bg-white p-8 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-xl transition-all duration-300 group animate-slide-up" style={{ animationDelay: '0.2s' }}>
                <div className="w-14 h-14 bg-heritage-gold/10 rounded-2xl flex items-center justify-center text-heritage-brown mb-6 group-hover:scale-110 transition-transform">
                    <BookOpen size={28} />
                </div>
                <h3 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">مكتبة ضخمة</h3>
                <p className="text-heritage-ink/70 leading-relaxed">
                    أكثر من <strong className="text-heritage-brown">1.4 مليون</strong> بيت شعر تغطي كافة العصور الأدبية، من الجاهلية وحتى العصر الحديث، مصنفة بدقة حسب البحر والقافية.
                </p>
            </div>

            {/* Tech Card */}
            <div className="bg-white p-8 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-xl transition-all duration-300 group animate-slide-up" style={{ animationDelay: '0.3s' }}>
                <div className="w-14 h-14 bg-heritage-gold/10 rounded-2xl flex items-center justify-center text-heritage-brown mb-6 group-hover:scale-110 transition-transform">
                    <Code size={28} />
                </div>
                <h3 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">تقنيات متطورة</h3>
                <p className="text-heritage-ink/70 leading-relaxed">
                    نستخدم نماذج لغوية متخصصة مثل <strong>ALLaM</strong> و <strong>Qwen</strong>، مدعومة بخوارزميات بحث هجين (Hybrid Search) لتقديم أفضل النتائج الممكنة.
                </p>
            </div>

            {/* Passion Card */}
            <div className="bg-white p-8 rounded-3xl border border-heritage-gold/10 shadow-sm hover:shadow-xl transition-all duration-300 group animate-slide-up" style={{ animationDelay: '0.4s' }}>
                <div className="w-14 h-14 bg-heritage-gold/10 rounded-2xl flex items-center justify-center text-heritage-brown mb-6 group-hover:scale-110 transition-transform">
                    <Heart size={28} />
                </div>
                <h3 className="text-2xl font-bold text-heritage-brown mb-4 font-poetry">صُنع بحب</h3>
                <p className="text-heritage-ink/70 leading-relaxed">
                    مشروع مفتوح المصدر يهدف لخدمة لغة الضاد وأهلها، وتسهيل الوصول إلى كنوزنا الأدبية باستخدام أحدث ما توصلت إليه التكنولوجيا.
                </p>
            </div>
        </div>

        {/* Footer CTA */}
        <div className="text-center animate-fade-in" style={{ animationDelay: '0.6s' }}>
            <button 
                onClick={onBack}
                className="px-10 py-4 bg-heritage-brown text-white rounded-full font-bold text-lg hover:bg-heritage-brown/90 transition-all shadow-lg hover:shadow-xl active:scale-95"
            >
                ابدأ رحلة البحث
            </button>
        </div>

      </div>
    </div>
  );
};

export default AboutPage;
