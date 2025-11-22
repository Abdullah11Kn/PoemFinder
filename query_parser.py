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
    poet: str = Field(default="", description="اسم الشاعر إن وجد (مثال: المتنبي)")
    era: str = Field(default="", description="العصر الأدبي (مثال: العصر العباسي)")
    meter: str = Field(default="", description="بحر القصيدة (مثال: الطويل)")
    rhyme: str = Field(default="", description="حرف القافية (مثال: م)")
    category: str = Field(default="", description="غرض القصيدة (مثال: غزل، مدح)")
    
    # Search Helpers
    keywords: List[str] = Field(default_factory=list, description="كلمات مفتاحية للبحث (3-5 كلمات)")
    embedding_prompt: str = Field(default="", description="وصف دلالي للبحث")
    emotions: List[str] = Field(default_factory=list, description="المشاعر الموجودة في النص")
    tone: str = Field(default="", description="نبرة النص (مثال: حزين، فخر)")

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

    def parse_metadata(self, user_query: str, use_comparison: bool = False) -> Dict[str, Any]:
        """
        Parse query and extract metadata.
        
        Args:
            user_query: User's search query
            use_comparison: If True and comparison_models set, run both models
        """
        if use_comparison and self.comparison_models:
            return self._parse_with_comparison(user_query)
        else:
            return self._parse_single_model(user_query, self.model_name)
    
    def _parse_with_comparison(self, user_query: str) -> Dict[str, Any]:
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
        
        # Return combined results with comparison flag
        return {
            "comparison_mode": True,
            "models": results,
            # Use primary model's result as default for backward compatibility
            **results[self.model_name]
        }
    
    def _parse_single_model(self, user_query: str, model_name: str) -> Dict[str, Any]:
        """
        Parse query using a single model.
        """
        print(f"🔍 Parsing with model: {model_name}...")
        
        schema = AnalysisTemplate.ollama_format()
        
        prompt = f"""
تعليمات صارمة: استخرج فقط المعلومات المذكورة صراحة في الاستعلام. لا تفترض أو تستنتج أي شيء.

الاستعلام: "{user_query}"

استخرج المعلومات التالية فقط إذا ذُكرت صراحة:
- poet: اسم الشاعر (فقط إذا ذُكر في الاستعلام)
- era: العصر (فقط إذا ذُكر مثل "العصر العباسي")
- meter: البحر الشعري (فقط إذا ذُكر)
- rhyme: القافية - احرف فقط (مثال: إذا قال "قافية اللام" اكتب "ل"، "قافية الميم" اكتب "م")
- category: الغرض الشعري (فقط إذا ذُكر مثل "غزل" أو "مدح" أو "رثاء")
- keywords: كلمات مفتاحية من الاستعلام نفسه (ليس من معرفتك عن الموضوع)
- embedding_prompt: إعادة صياغة بسيطة للاستعلام للبحث الدلالي
- emotions: المشاعر (فقط إذا ذُكرت صراحة مثل "حزين" أو "فرح")
- tone: نبرة النص (فقط إذا ذُكرت صراحة)

تحويل أسماء الحروف للقافية:
اللام → ل، الميم → م، النون → ن، القاف → ق، الباء → ب، الراء → ر، الدال → د، الفاء → ف

قواعد مهمة:
1. إذا لم يُذكر شيء، اتركه فارغاً ""
2. لا تستنتج الغرض من اسم الشاعر (مثلاً: أبو العلاء المعري لا يعني رثاء)
3. لا تستنتج المشاعر من الموضوع
4. استخرج فقط ما قاله المستخدم حرفياً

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
