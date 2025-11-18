from __future__ import annotations

from typing import Dict, List, Literal, Optional, Annotated

from pydantic import BaseModel, Field, conint


Tone = Literal[
    "رومانسي",
    "حزين",
    "متفائل",
    "ساخر",
    "تأملي",
    "حماسي",
    "ملهم",
    "وطني",
    "ديني",
    "فلسفي",
    "عبثي",
    "درامي",
    "تراجيدي",
    "فكاهي",
    "حنيني",
    "غامض",
    "هادئ",
    "غضبي",
    "منكسر",
    "عميق",
    "سطحي",
    "ملحمي",
    "روحاني",
    "واقعي",
    "غير محدد",
]

RelationshipStage = Literal[
    "بداية حب",
    "حب من طرف واحد",
    "شوق بعد غياب",
    "فراق",
    "حب سري",
    "حب قديم",
    "صداقة",
    "عائلة",
    "حب عميق",
    "حب متقلب",
    "حب مستحيل",
    "حب متبادل",
    "وفاء وندم",
    "ذكرى قديمة",
    "حنين إلى الماضي",
    "انتقام عاطفي",
    "التعافي من فراق",
    "خطبة/استعداد لزواج",
    "زواج مستقر",
    "طلاق حديث",
    "حيرة في المشاعر",
    "غير محدد",
]

PreferredStyle = Literal[
    "كلاسيكي قديم",
    "كلاسيكي حديث",
    "حديث معاصر",
    "شعر حر",
    "نثر شعري",
    "نبطي/سعودي",
    "قصيدة موشح",
    "ملحمي",
    "قصير جداً",
    "قصير",
    "متوسط",
    "طويل",
    "ملحون/مواليا",
    "أيّهما",
    "غير محدد",
]

PoeticForm = Literal[
    "شعر عمودي",
    "شعر حر",
    "قصيدة نثرية",
    "موشح",
    "تفعيلة",
    "مربع",
    "رباعية",
    "خماسية",
    "نبطي",
    "أيّهما",
    "غير محدد",
]

PreferredBahr = Literal[
    "بسيط",
    "خفيف",
    "دوبيت",
    "رجز",
    "رمل",
    "زجل",
    "سريع",
    "سلسلة",
    "شعر حر",
    "صخري",
    "طويل",
    "عامي",
    "عدة أبحر",
    "كامل",
    "كان كان",
    "لويحاني",
    "متدارك",
    "متقارب",
    "مجتث",
    "مديد",
    "مسحوب",
    "مضارع",
    "مقتضب",
    "منسرح",
    "مواليا",
    "موشح",
    "هجيني",
    "هزج",
    "وافر",
    "أيّهما",
    "غير محدد",
]

PreferredBahrSubtype = Literal[
    "تام",
    "مجزوء",
    "مشطور",
    "مقطوع",
    "مخلع",
    "منهوك",
    "احذ",
    "أيّهما",
    "غير محدد",
]

PreferredRhymeLetter = Literal[
    "أ",
    "ؤ",
    "ا",
    "ب",
    "ة",
    "ت",
    "ث",
    "ج",
    "ح",
    "خ",
    "د",
    "ذ",
    "ر",
    "ز",
    "س",
    "ش",
    "ص",
    "ض",
    "ط",
    "ظ",
    "ع",
    "غ",
    "ف",
    "ق",
    "ك",
    "ل",
    "لا",
    "م",
    "ن",
    "ه",
    "و",
    "ي",
    "غير محدد",
]

TimeReference = Literal[
    "الماضي البعيد",
    "الماضي القريب",
    "الحاضر",
    "المستقبل",
    "ذكريات متكررة",
    "زمن ممتد",
    "غير محدد",
]

PoeticGoal = Literal[
    "مواساة",
    "تفريغ حزن",
    "تعبير عن شوق",
    "تهدئة",
    "تحفيز",
    "إلهام",
    "تمكين",
    "اعتذار",
    "اعتراف حب",
    "تحدي/قوة",
    "تأمل روحي",
    "احتفال",
    "سرد قصة",
    "نصح وإرشاد",
    "غير محدد",
]

StoryPerspective = Literal["أنا", "نحن", "أنت", "أنتِ", "هو/هي", "هم/هن", "غير محدد"]

AudienceFocus = Literal[
    "الذات",
    "الحبيب/الشريك",
    "العائلة",
    "الأصدقاء",
    "الوطن",
    "القبيلة",
    "الله",
    "الخصم",
    "الجمهور العام",
    "المفقود",
    "غير محدد",
]

SentimentPolarity = Literal[
    "إيجابي جداً",
    "إيجابي",
    "محايد إيجابي",
    "محايد تماماً",
    "محايد سلبي",
    "سلبي",
    "سلبي جداً",
    "مختلط متوازن",
    "مختلط بميل إيجابي",
    "مختلط بميل سلبي",
]

LengthPreference = Literal[
    "جداً قصيرة",
    "قصيرة جداً",
    "قصيرة",
    "متوسطة قصيرة",
    "متوسطة",
    "متوسطة طويلة",
    "طويلة",
    "طويلة جداً",
    "ملحمية",
    "غير محدد",
]

LanguageRegister = Literal[
    "فصحى كلاسيكية",
    "فصحى حديثة",
    "فصحى مع عامية",
    "عامية سعودية",
    "عامية خليجية",
    "عامية مصرية",
    "نبطي/لهجي",
    "مزيج متوازن",
    "مزيج بميل فصحى",
    "مزيج بميل عامية",
    "غير محدد",
]

RegionalDialect = Literal[
    "سعودي",
    "سعودي نجدي",
    "سعودي حجازي",
    "سعودي جنوبي",
    "سعودي شرقي",
    "سعودي شمالي",
    "خليجي",
    "إماراتي",
    "كويتي",
    "قطري",
    "بحريني",
    "يمني",
    "عماني",
    "فصحى",
    "متعدد اللهجات",
    "غير محدد",
]

MetaphorDensity = Literal[
    "مباشر وحرفي",
    "قليل من المجاز",
    "متوسط",
    "كثيف",
    "شديد التكثيف",
    "غير محدد",
]

RhymePreference = Literal[
    "موحد (قافية واحدة)",
    "سياق",
    "حر (بلا قافية)",
    "داخلي",
    "مزدوج",
    "معقد",
    "أيّهما",
    "غير محدد",
]

Pace = Literal[
    "بطيء جداً وهادئ",
    "بطيء وتأملي",
    "متوسط",
    "سريع وحيوي",
    "سريع جداً ومتسارع",
    "متنوع",
    "غير محدد",
]

ComplexityLevel = Literal[
    "بسيط جداً",
    "بسيط",
    "متوسط",
    "معقد",
    "معقد جداً",
    "غير محدد",
]

EraPreference = Literal[
    "جاهلي",
    "إسلامي مبكر",
    "عباسي",
    "أندلسي",
    "عثماني",
    "حديث (1800-1950)",
    "معاصر (1950-الآن)",
    "عصري جداً (2000-الآن)",
    "أيّهما",
    "غير محدد",
]

PoetGenderPreference = Literal["ذكر", "أنثى", "مختلط", "غير محدد"]

ExplanationLevel = Literal[
    "بسيط جداً",
    "بسيط",
    "متوسط",
    "تفصيلي",
    "تفصيلي جداً",
    "أكاديمي",
]

PoemCategory = Literal[
    "عموديه",
    "قصائد ابتهال",
    "قصائد اعتذار",
    "قصائد الاناشيد",
    "قصائد المعلقات",
    "قصائد جود وكرم",
    "قصائد حزينه",
    "قصائد حكمة",
    "قصائد دينية",
    "قصائد ذم",
    "قصائد رثاء",
    "قصائد رحمة",
    "قصائد رومنسيه",
    "قصائد سياسية",
    "قصائد شوق",
    "قصائد صبر",
    "قصائد عامه",
    "قصائد عتاب",
    "قصائد عدل",
    "قصائد غزل",
    "قصائد فراق",
    "قصائد قصيره",
    "قصائد مدح",
    "قصائد نصيحة",
    "قصائد هجاء",
    "قصائد وطنيه",
    "غير محدد",
]

Theme = Literal[
    "الحب والرومانسية",
    "الفراق والبعد",
    "الوطن والانتماء",
    "الدين والإيمان",
    "الشجاعة والبطولة",
    "الكرامة والعزة",
    "الطبيعة والجمال",
    "الزمن والموت",
    "الفلسفة والحكمة",
    "الحنين والذكريات",
    "الصداقة والوفاء",
    "العدل والظلم",
    "الأمل والتفاؤل",
    "اليأس والقنوط",
    "الغدر والخيانة",
    "الفخر والاعتزاز",
    "العائلة والقبيلة",
    "المسؤولية الاجتماعية",
    "السفر والتيه",
    "الصبر والانتظار",
    "الحروب والملاحم",
    "التوبة والروحانيات",
    "المرح والفكاهة",
    "الهوية واللغة",
    "الشوق واللقاء",
    "القيم البدوية",
    "الذكريات الحضرية",
    "غير محدد",
]

AvoidTopic = Literal[
    "الحب والرومانسية",
    "الفراق والبعد",
    "الوطن والانتماء",
    "الدين والإيمان",
    "الشجاعة والبطولة",
    "الكرامة والعزة",
    "الغدر والخيانة",
    "الغزل الصريح",
    "الخمر والمجون",
    "الهجاء الشخصي",
    "السياسة المباشرة",
    "اللغة البذيئة",
    "وصف الجسد",
    "الحروب والملاحم",
    "غير محدد",
]


class AnalysisTemplate(BaseModel):
    query_summary: str = Field(
        ...,
        description="جملة أو جملتان تختصران نية المستخدم الشعورية وما يبحث عنه لتغذية طبقة إعادة الترتيب والبحث الدلالي.",
    )
    situation_context: str = Field(
        ...,
        description="تفاصيل إضافية حول الحدث أو القصة أو الذكريات التي وردت في رسالة المستخدم ويمكن استخدامها كمرجع سردي.",
    )
    emotions: List[str] = Field(
        ...,
        description="المشاعر الأساسية (أكثر من 100 كلمة عاطفية عربية موزعة على 15 فئة رئيسية).",
        min_length=1,
        max_length=6,
    )
    intensity: conint(ge=1, le=5) = Field(
        ...,
        description="مستوى شدة المشاعر. 1=هادئ جداً، 5=ساحق جداً",
    )
    tone: Tone
    relationship_stage: RelationshipStage
    preferred_style: PreferredStyle
    poetic_form: PoeticForm
    preferred_bahr: PreferredBahr
    preferred_bahr_subtype: PreferredBahrSubtype
    preferred_rhyme_letter: PreferredRhymeLetter
    poem_categories: List[PoemCategory] = Field(..., min_length=1, max_length=3)
    keywords: List[str] = Field(..., min_length=3, max_length=12)
    location_mentions: List[str] = Field(..., max_length=5)
    time_reference: TimeReference
    poetic_goal: PoeticGoal
    story_perspective: StoryPerspective
    audience_focus: AudienceFocus
    name_mentioned: Optional[str] = None
    sentiment_polarity: SentimentPolarity
    length_preference: LengthPreference
    language_register: LanguageRegister
    regional_dialect: RegionalDialect
    themes: List[Theme] = Field(..., min_length=1, max_length=5)
    avoid_topics: List[AvoidTopic] = Field(..., max_length=4)
    metaphor_density: MetaphorDensity
    rhyme_preference: RhymePreference
    pace: Pace
    complexity_level: ComplexityLevel
    era_preference: EraPreference
    poet_gender_preference: PoetGenderPreference
    nsfw: bool
    explanation_level: ExplanationLevel
    embedding_prompt: str = Field(..., min_length=25)
    confidence: conint(ge=1, le=5)
    ambiguity_level: conint(ge=1, le=5)
    context_clarity: conint(ge=1, le=5)
    debug_notes: Optional[str] = None

    @staticmethod
    def ollama_format() -> Dict:
        """
        Return the JSON schema that can be passed to Ollama's `format` parameter
        to force structured output. Removes English titles to keep schema Arabic-focused.
        """
        schema = AnalysisTemplate.model_json_schema()

        def remove_english_titles(obj):
            """Recursively remove English 'title' fields from schema while keeping descriptions."""
            if isinstance(obj, dict):
                # Remove 'title' key but keep 'description' (which is in Arabic)
                if 'title' in obj:
                    del obj['title']
                # Recursively process all nested objects
                for key, value in obj.items():
                    remove_english_titles(value)
            elif isinstance(obj, list):
                for item in obj:
                    remove_english_titles(item)

        remove_english_titles(schema)
        return schema


if __name__ == "__main__":
    import json

    print(json.dumps(AnalysisTemplate.ollama_format(), ensure_ascii=False, indent=2))
