#!/usr/bin/env python3
"""
Query Parser - Extract ONLY explicitly mentioned metadata from user queries
Don't guess or hallucinate - only extract what's clearly stated
"""

import json
import requests
from typing import Dict, Optional, Any
from csv_indexer import PoemsIndexer


class QueryParser:
    """Parse user queries to extract ONLY explicit metadata."""

    def __init__(
        self,
        indexer: PoemsIndexer,
        model_name: str = "iKhalid/ALLaM:7b",
        ollama_url: str = "http://localhost:11434",
    ):
        """
        Initialize parser with indexer and model.

        Args:
            indexer: PoemsIndexer instance
            model_name: Name of Ollama model
            ollama_url: URL of Ollama server
        """
        self.indexer = indexer
        self.model_name = model_name
        self.ollama_url = ollama_url

    def parse_metadata(self, user_query: str) -> Dict[str, Any]:
        """
        Extract ONLY explicitly mentioned metadata from query.
        Don't guess, don't hallucinate - only extract what's clearly stated.

        Returns dict with:
        - poet: str or None (only if explicitly named)
        - meter: str or None (only if explicitly mentioned)
        - era: str or None (only if explicitly mentioned)
        - type: str or None (only if explicitly mentioned)
        - query_summary: str (emotional/thematic intent)
        """
        prompt = f"""أنت متخصص في تحليل استعلامات الشعر.

IMPORTANT: استخرج ONLY المعلومات التي ذُكرت EXPLICITLY في السؤال.
لا تخمن، لا تفترض - فقط استخرج ما هو واضح مباشر.

استعلام المستخدم: "{user_query}"

إذا ذُكر الشاعر باسمه مباشرة → استخرج الاسم
إذا لم يُذكر → ضع null

إذا ذُكر البحر/الوزن باسمه → استخرج الاسم
إذا لم يُذكر → ضع null

نفس الشيء للعصر والنوع - ONLY إذا ذُكرت explicitly.

أرجع JSON فقط (بدون نص إضافي):
{{
  "poet": "اسم الشاعر إذا ذُكر، وإلا null",
  "meter": "البحر إذا ذُكر، وإلا null",
  "era": "العصر إذا ذُكر، وإلا null",
  "type": "نوع القصيدة إذا ذُكر، وإلا null",
  "query_summary": "ملخص ما يبحث عنه المستخدم عاطفياً وموضوعياً"
}}"""

        try:
            print("🔍 Parsing query...")
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=60,
            )

            if response.status_code != 200:
                print(f"⚠️  Parser warning: API returned {response.status_code}")
                return self._create_default_metadata(user_query)

            response_text = response.json().get("response", "")

            # Extract JSON
            try:
                start = response_text.find("{")
                end = response_text.rfind("}") + 1
                if start >= 0 and end > start:
                    data = json.loads(response_text[start:end])
                else:
                    return self._create_default_metadata(user_query)
            except json.JSONDecodeError:
                return self._create_default_metadata(user_query)

            # Use extracted data directly (trust the AI)
            return self._process_metadata(data)

        except Exception as e:
            print(f"⚠️  Parser error: {e}")
            return self._create_default_metadata(user_query)

    def _process_metadata(self, data: Dict) -> Dict[str, Any]:
        """Process extracted metadata."""
        result = {
            "poet": None,
            "poet_found": True,
            "meter": None,
            "era": None,
            "type": None,
            "query_summary": data.get("query_summary", "بحث عن شعر"),
        }

        # Only use extracted values, minimal processing
        poet = data.get("poet")
        if poet and poet.lower() not in ["null", "none", ""]:
            # Verify poet exists
            found_poet = self.indexer.find_poet(poet)
            if found_poet:
                result["poet"] = found_poet
                result["poet_found"] = True
            else:
                result["poet"] = poet
                result["poet_found"] = False

        # Use meter directly if extracted
        meter = data.get("meter")
        if meter and meter.lower() not in ["null", "none", ""]:
            result["meter"] = meter

        # Use era directly if extracted
        era = data.get("era")
        if era and era.lower() not in ["null", "none", ""]:
            result["era"] = era

        # Use type directly if extracted
        poem_type = data.get("type")
        if poem_type and poem_type.lower() not in ["null", "none", ""]:
            result["type"] = poem_type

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
        }
