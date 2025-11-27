#!/usr/bin/env python3
"""
Query Parser - Extract metadata using structured LLM output (AnalysisTemplate)
"""

import json
import requests
import logging
from typing import Dict, Any, Optional, List
import re
import time
from pydantic import BaseModel, Field
from arabic_utils import normalize_arabic
from csv_indexer import PoemsIndexer

# Configure logging
logger = logging.getLogger(__name__)
import config

class AnalysisTemplate(BaseModel):
    """Structured output for poem analysis (Optimized for Arabic LLMs)."""
    # Core Metadata (Simple names, Arabic descriptions)
    poet: str = Field(default="", description="اسم الشاعر إن وجد (مثال: المتنبي). استخدم نص فارغ \"\" إذا لم يُذكر")
    era: str = Field(default="", description="العصر الأدبي (مثال: العصر العباسي). استخدم نص فارغ \"\" إذا لم يُذكر")
    meter: str = Field(default="", description="بحر القصيدة (مثال: الطويل). استخدم نص فارغ \"\" إذا لم يُذكر")
    rhyme: str = Field(default="", description="حرف القافية (مثال: م). استخدم نص فارغ \"\" إذا لم يُذكر")
    category: str = Field(default="", description="غرض القصيدة (مثال: غزل، مدح). استخدم نص فارغ \"\" إذا لم يُذكر")
    
    # Search Helpers
    keywords: List[str] = Field(default_factory=list, description="كلمات مفتاحية للبحث (3-5 كلمات). استخدم قائمة فارغة [] إذا لم توجد")
    embedding_prompt: str = Field(default="", description="وصف دلالي للبحث. استخدم نص فارغ \"\" إذا لم يُذكر")
    emotions: List[str] = Field(default_factory=list, description="المشاعر الموجودة في النص. استخدم قائمة فارغة [] إذا لم تُذكر صراحة")
    tone: str = Field(default="", description="نبرة النص (مثال: حزين، فخر). استخدم نص فارغ \"\" إذا لم تُذكر")
    alpha: float = Field(default=0.6, description="قيمة التوازن بين البحث الدلالي والبحث بالكلمات (0.0 إلى 1.0). 1.0 يعني بحث دلالي كامل، 0.0 يعني بحث كلمات دقيق.")

    @classmethod
    def ollama_format(cls):
        """Return the JSON schema for Ollama."""
        return cls.model_json_schema()

class QueryParser:
    """Parse user queries to extract metadata using structured LLM output."""

    def __init__(
        self, 
        indexer: PoemsIndexer,
        model_name: str = config.OLLAMA_MODEL,
        ollama_url: str = config.OLLAMA_URL,
        comparison_models: List[str] = None  # For A/B testing
    ):
        """
        Initialize QueryParser with optional model comparison.
        
        Args:
            indexer: PoemsIndexer instance
            model_name: Primary model name
            ollama_url: Ollama API URL
            comparison_models: List of additional models to compare (e.g., ['qwen3:8b'])
        """
        self.indexer = indexer
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.comparison_models = comparison_models or []

    def parse_metadata(self, user_query: str, use_comparison: bool = False, preferred_model: str = None) -> Dict[str, Any]:
        """
        Parse query and extract metadata.
        
        Args:
            user_query: User's search query
            use_comparison: If True and comparison_models set, run both models
            preferred_model: The model to use for the final result
        """
        if use_comparison and self.comparison_models:
            return self._parse_with_comparison(user_query, preferred_model)
        else:
            # If specific model requested but no comparison, use it
            target_model = preferred_model if preferred_model else self.model_name
            return self._parse_single_model(user_query, target_model)
    
    def _parse_with_comparison(self, user_query: str, preferred_model: str = None) -> Dict[str, Any]:
        """
        Run multiple models and return comparison results.
        """
        print(f"\n🔬 A/B Testing Mode: Comparing {len(self.comparison_models) + 1} models...")
        
        results = {}
        
        # Run primary model
        print(f"\n  Model 1: {self.model_name}")
        results[self.model_name] = self._parse_single_model(user_query, self.model_name)
        
        # Run comparison models
        for idx, model in enumerate(self.comparison_models, 2):
            print(f"\n  Model {idx}: {model}")
            try:
                results[model] = self._parse_single_model(user_query, model)
            except Exception as e:
                print(f"  ⚠️ Model {model} failed: {e}")
                results[model] = {"error": str(e)}
        
        # Determine which result to use as primary
        primary_result = None
        if preferred_model and preferred_model in results:
            print(f"\n👉 Using preferred model: {preferred_model}")
            primary_result = results[preferred_model]
        else:
            print(f"\n👉 Using default model: {self.model_name}")
            primary_result = results[self.model_name]

        # Return combined results with comparison flag
        return {
            "comparison_mode": True,
            "models": results,
            # Use selected model's result as default for backward compatibility
            **primary_result
        }
    
    def _parse_single_model(self, user_query: str, model_name: str) -> Dict[str, Any]:
        """
        Parse query using a single model.
        """
        print(f"🔍 Parsing with model: {model_name}...")
        
        schema = AnalysisTemplate.ollama_format()
        
        prompt = f"""
تعليمات صارمة: استخرج فقط المعلومات المذكورة صراحة في الاستعلام. لا تفترض أو تستنتج أي شيء.

قاعدة أساسية: اكتب قيمة الحقل بنفس النص الذي استخدمه المستخدم في الاستعلام، بدون إعادة صياغة أو ترجمة أو اختصار (ما عدا حقل embedding_prompt).

الاستعلام: "{user_query}"

استخرج المعلومات التالية:

1. poet (اسم الشاعر):
   - لـ poet انسخ اسم الشاعر من الاستعلام كما هو حرفياً
   - فقط إذا ذُكر اسم الشاعر في الاستعلام
   - مثال: إذا قال المستخدم "المتنبي" اكتب "المتنبي"، إذا قال "أبو الطيب المتنبي" اكتب "أبو الطيب المتنبي"

2. era (العصر):
   - لـ era انسخ عبارة العصر كما ظهرت في الاستعلام
   - أمثلة: "العصر الجاهلي"، "العصر العباسي"، "صدر الإسلام"، "العصر الحديث"
   - لا تترجم أو تختصر

3. meter (البحر الشعري):
   - لـ meter انسخ اسم البحر كما كتبه المستخدم
   - أمثلة: "بحر الرجز"، "الرجز"، "الطويل"، "البسيط"
   - لا تضف أو تحذف كلمة "بحر"

4. category (الغرض الشعري):
   - لـ category انسخ الغرض كما ذكره المستخدم
   - أمثلة: "رثاء"، "مدح"، "غزل"، "هجاء"
   - لا تستنتج الغرض من اسم الشاعر

5. alpha (قيمة التوازن 0.0 - 1.0):
   - حدد قيمة alpha بناءً على نوع الاستعلام:
   - 1.0 (بحث دلالي بحت): للبحث عن معاني، مشاعر، أو مواضيع عامة (مثال: "قصيدة عن الحزن"، "شعر عن الشجاعة").
   - 0.0 (بحث كلمات دقيق): للبحث عن كلمات محددة في نص البيت، أو شطر بيت محدد (مثال: "كلمة سيف"، "شطر بيت...").
   - 0.5 (متوازن): للبحث المختلط (مثال: "قصيدة حزينة للمتنبي").
   - ملاحظة: لا تخفض قيمة alpha بسبب القافية أو البحر، لأنها تُعالج بفلتر منفصل.

5. rhyme (القافية):
   - استخرج حرف القافية فقط
   - إذا قال "قافية اللام" اكتب "ل"، "قافية الميم" اكتب "م"
   - تحويل: اللام→ل، الميم→م، النون→ن، القاف→ق، الباء→ب، الراء→ر، الدال→د، الفاء→ف

6. keywords (كلمات مفتاحية):
   - اختر ٣ إلى ٥ كلمات مفتاحية مهمة من الاستعلام نفسه
   - ممنوع إضافة كلمات غير موجودة في الاستعلام
   - ممنوع تكرار الكلمات
   - تجنّب حروف الجر (في، على، من، إلى...) والضمائر (أنا، أنت، هو...)
   - ممنوع استخدام الكلمات العامة جداً مثل: "قصيدة"، "شعر"، "أبيات"، "اريد"، "ابغى"، "عن"، "بحر"، "قافية"
   - ركز على الأسماء والصفات المميزة فقط (مثل: "المتنبي"، "غزل"، "حزين"، "الليل")

7. embedding_prompt (وصف للبحث الدلالي):
   - أعد صياغة الاستعلام في جملة أو عبارة قصيرة وواضحة (٣–٢٠ كلمة)
   - احذف عبارات الطلب مثل: «أريد»، «اعطني»، «لو سمحت»، «ممكن»
   - لا تضف أسماء شعراء أو عصور أو بحور أو أغراض جديدة غير المذكورة في الاستعلام
   - لا تضف أمثلة أبيات أو معلومات من معرفتك الخاصة

8. emotions (المشاعر):
   - كلمات تصف شعوراً صريحاً (حزين، سعيد، غاضب، يائس، إلخ)
   - فقط إذا كتبها المستخدم صراحة
   - لا تستنتج المشاعر من الموضوع

9. tone (النبرة):
   - وصف للأسلوب/الصوت فقط إذا طلبه المستخدم صراحة (بنبرة حماسية، بأسلوب ساخر، بأسلوب رسمي)
   - لا تستنتج النبرة من الموضوع

قواعد التنسيق الصارمة:
- أجب بكائن JSON واحد فقط (One JSON Object)، بدون أي نص إضافي أو تعليقات أو Markdown.
- الحقول النصية يجب أن تكون سلاسل نصية JSON (Strings).
- الحقول القائمة يجب أن تكون مصفوفات نصية JSON (Arrays of Strings).

قواعد القيم الفارغة:
- للحقول النصية (poet, era, meter, rhyme, category, embedding_prompt, tone): إذا لم يُذكر → استخدم ""
- للحقول القائمة (keywords, emotions): إذا لم تُذكر → استخدم []

أمثلة توضيحية (Few-Shot Examples):

مثال 1:
الاستعلام: "ابغا قصيدة للشاعر ابن الزيات بقافية الفاء"
الإجابة الصحيحة:
{{
    "poet": "ابن الزيات",
    "era": "",
    "meter": "",
    "rhyme": "ف",
    "category": "",
    "keywords": ["ابن الزيات"],
    "embedding_prompt": "قصيدة للشاعر ابن الزيات تنتهي بحرف الفاء",
    "emotions": [],
    "tone": ""
}}
(لاحظ: لم نستنتج العصر العباسي ولا الرثاء. القافية "ف". الكلمات المفتاحية خالية من "قصيدة" و"قافية")

مثال 2:
الاستعلام: "قصائد حزينة من العصر الجاهلي"
الإجابة الصحيحة:
{{
    "poet": "",
    "era": "العصر الجاهلي",
    "meter": "",
    "rhyme": "",
    "category": "",
    "keywords": ["حزينة", "العصر الجاهلي"],
    "embedding_prompt": "قصائد حزينة تعود للعصر الجاهلي",
    "emotions": ["حزين"],
    "tone": ""
}}

مثال 3:
الاستعلام: "شعر غزل للمتنبي"
الإجابة الصحيحة:
{{
    "poet": "المتنبي",
    "era": "",
    "meter": "",
    "rhyme": "",
    "category": "غزل",
    "keywords": ["غزل", "المتنبي"],
    "embedding_prompt": "شعر غزل للشاعر المتنبي",
    "emotions": [],
    "tone": ""
}}

أجب بصيغة JSON فقط.
"""

        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": model_name,  # Use parameter, not self.model_name
                    "prompt": prompt,
                    "format": schema,  # Force structured output
                    "stream": False,
                    "options": {
                        "temperature": 0.1  # Low temperature for deterministic extraction
                    }
                },
                timeout=60,
            )

            if response.status_code != 200:
                print(f"⚠️  Parser warning: API returned {response.status_code}")
                return self._create_default_metadata(user_query)

            response_text = response.json().get("response", "")
            
            # Parse JSON
            try:
                data = json.loads(response_text)
            except json.JSONDecodeError:
                print("⚠️  Failed to parse JSON from LLM")
                return self._create_default_metadata(user_query)

            # Process and map to internal format
            return self._process_metadata(data, user_query)

        except Exception as e:
            print(f"⚠️  Parser error: {e}")
            return self._create_default_metadata(user_query)

    def _process_metadata(self, data: Dict, original_query: str) -> Dict[str, Any]:
        """
        Map AnalysisTemplate fields to the system's metadata format.
        """
        # Initialize with defaults
        result = {
            "poet": None,
            "poet_found": True,
            "meter": None,
            "era": None,
            "type": None,
            "rhyme": None,
            "query_summary": data.get("embedding_prompt", original_query),
            "full_analysis": data
        }

        # Map Poet
        poet = data.get("poet")
        if poet and poet.strip():
            # Try exact/fuzzy match first
            found_poet = self.indexer.find_poet(poet)
            if not found_poet:
                # Try normalized match
                found_poet = self.indexer.find_poet(normalize_arabic(poet))
            
            if found_poet:
                result["poet"] = found_poet
                result["poet_found"] = True
            else:
                result["poet"] = poet
                result["poet_found"] = False

        # Map Rhyme
        rhyme = data.get("rhyme")
        if rhyme and rhyme.strip():
            found_rhyme = self.indexer.find_rhyme(rhyme)
            if not found_rhyme:
                found_rhyme = self.indexer.find_rhyme(normalize_arabic(rhyme))
            
            if found_rhyme:
                result["rhyme"] = found_rhyme

        # Map Meter
        meter = data.get("meter")
        if meter and meter.strip():
            # Map Arabic/English inputs to Index Values (Transliterated English)
            meter_map = {
                # Arabic -> Transliterated
                'الطويل': 'taweel',
                'البسيط': 'baseet',
                'الكامل': 'kamil', # Note: kamil seems missing from index, but mapping for completeness
                'الوافر': 'wafir',
                'الخفيف': 'khafif',
                'الهزج': 'hazaj',
                'الرجز': 'rajaz',
                'الرمل': 'ramal',
                'السريع': 'sari',
                'المنسرح': 'munsarih',
                'المجتث': 'mujtath',
                'المضارع': 'mudari',
                'المقتضب': 'muqtadab',
                'المتدارك': 'mutadarak',
                'المتقارب': 'mutaqarib',
                
                # English -> Transliterated
                'tawil': 'taweel',
                'basit': 'baseet',
                'kamil': 'kamil',
                'wafir': 'wafir',
                'khafif': 'khafif',
                'hazaj': 'hazaj',
                'rajaz': 'rajaz',
                'ramal': 'ramal',
                'sari': 'sari',
                'munsarih': 'munsarih',
                'mujtath': 'mujtath',
                'mudari': 'mudari',
                'muqtadab': 'muqtadab',
                'mutadarak': 'mutadarak',
                'mutaqarb': 'mutaqarib'
            }
            m = meter.strip()
            m_norm = normalize_arabic(m)
            
            # Try to find mapped value
            mapped_meter = meter_map.get(m) or meter_map.get(m.lower()) or meter_map.get(m_norm)
            
            target_meter = mapped_meter if mapped_meter else m
            
            found_meter = self.indexer.find_meter(target_meter)
            if not found_meter:
                found_meter = self.indexer.find_meter(normalize_arabic(target_meter))
                
            if found_meter:
                result["meter"] = found_meter

        # Map Era
        era = data.get("era")
        if era and era.strip():
            # Map Arabic/English inputs to Index Values (which are English/Transliterated)
            era_map = {
                # Arabic -> English Index
                'العصر العباسي': 'Abbasid',
                'عباسي': 'Abbasid',
                'العصر الأموي': 'Umayyad',
                'أموي': 'Umayyad',
                'العصر الجاهلي': 'Pre_Islam',
                'جاهلي': 'Pre_Islam',
                'عصر صدر الإسلام': 'Islamic',
                'صدر الإسلام': 'Islamic',
                'العصر الأندلسي': 'Andalusian',
                'أندلسي': 'Andalusian',
                'الأندلس': 'Andalusian',
                'العصر العثماني': 'Ottoman',
                'عثماني': 'Ottoman',
                'العصر الحديث': 'Modern',
                'حديث': 'Modern',
                'العصر المملوكي': 'Mamluk',
                'مملوكي': 'Mamluk',
                'العصر الأيوبي': 'Ayyubid',
                'أيوبي': 'Ayyubid',
                'العصر الفاطمي': 'Fatimid',
                'فاطمي': 'Fatimid',
                
                # English Lower -> English Index (Normalization)
                'abbasid': 'Abbasid',
                'umayyad': 'Umayyad',
                'pre-islamic': 'Pre_Islam',
                'jahili': 'Pre_Islam',
                'islamic': 'Islamic',
                'andalusian': 'Andalusian',
                'ottoman': 'Ottoman',
                'modern': 'Modern',
                'mamluk': 'Mamluk',
                'ayubid': 'Ayyubid',
                'fatimid': 'Fatimid'
            }
            e = era.strip()
            # Normalize input first to handle Alef/Hamza variations in lookup key
            e_norm = normalize_arabic(e)
            
            # Try to find mapped value using normalized key
            # We need to normalize keys in map too or just handle common variations
            # For simplicity, we check direct, lower, and normalized
            
            mapped_era = era_map.get(e) or era_map.get(e.lower()) or era_map.get(e_norm)
            
            target_era = mapped_era if mapped_era else e
            
            found_era = self.indexer.find_era(target_era)
            if not found_era:
                found_era = self.indexer.find_era(normalize_arabic(target_era))
                
            if found_era:
                result["era"] = found_era

        # Map Type (Theme)
        theme = data.get("category") # Changed from 'category' to 'theme' in the instruction, but 'category' is in AnalysisTemplate
        if theme and theme.strip():
            found_type = self.indexer.find_type(theme)
            if not found_type:
                found_type = self.indexer.find_type(normalize_arabic(theme))
                
            if found_type:
                result["type"] = found_type

        return result

    def _create_default_metadata(self, query: str) -> Dict[str, Any]:
        """Create default metadata dict when parsing fails."""
        return {
            "poet": None,
            "poet_found": True,
            "meter": None,
            "era": None,
            "type": None,
            "query_summary": query,
            "full_analysis": {}
        }
    def _strip_thinking_tags(self, text: str) -> str:
        """
        Remove thinking tags and internal reasoning from LLM output.
        
        Args:
            text: Raw LLM response
            
        Returns:
            Cleaned text without thinking tags
        """
        if not text:
            return text
            
        # Remove <thinking>...</thinking> tags and their content
        text = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove other common chain-of-thought markers
        text = re.sub(r'<thought>.*?</thought>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'\[thinking\].*?\[/thinking\]', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Clean up extra whitespace
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)  # Replace multiple newlines with double newline
        text = text.strip()
        
        return text
    
    def get_raw_answer(self, query: str, model_name: str = None) -> str:
        """
        Get a direct raw answer from the LLM for the user's query.
        
        Args:
            query: User's search query
            model_name: Optional model override
            
        Returns:
            String containing the LLM's detailed answer (with thinking tags removed)
        """
        target_model = model_name or self.model_name
        
        # Enhanced prompt for longer, more detailed responses
        system_prompt = (
            "انت باحث متخصص في الشعر العربي. قم بالرد على هذا الطلب بتفصيل:\n"
            "1. اذكر القصيدة الأقرب للطلب (قصيدة حقيقية فقط)\n"
            "2. اذكر اسم الشاعر والعصر\n"
            "3. اكتب بعض الأبيات المميزة من القصيدة\n"
            "4. قدم نبذة قصيرة عن القصيدة أو سياقها\n\n"
            "تعليمات صارمة:\n"
            "- لا تؤلف أي قصيدة من عندك\n"
            "- فقط القصائد التي قالها الشعراء العرب مسموحة\n"
            "- اجعل الإجابة مفصلة ومفيدة (200-300 كلمة تقريباً)"
        )
        
        try:
            payload = {
                "model": target_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                "stream": False,
                "options": {
                    "temperature": 0.7,  # Slightly creative but grounded
                    "num_ctx": 8192,  # Increased context window
                    "num_predict": 512  # Allow longer responses (~200-300 words in Arabic)
                }
            }
            
            response = requests.post(f"{self.ollama_url}/api/chat", json=payload)
            response.raise_for_status()
            
            result = response.json()
            raw_content = result.get("message", {}).get("content", "")
            
            # Strip thinking tags before returning
            return self._strip_thinking_tags(raw_content)
            
        except Exception as e:
            logger.error(f"Error getting raw answer: {e}")
            return ""
