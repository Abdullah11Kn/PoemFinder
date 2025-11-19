#!/usr/bin/env python3
"""
Query Parser - Extract metadata using structured LLM output (AnalysisTemplate)
"""

import json
import requests
from typing import Dict, Optional, Any
from csv_indexer import PoemsIndexer
from feelings_analyzer import AnalysisTemplate
import config

class QueryParser:
    """Parse user queries to extract metadata using structured LLM output."""

    def __init__(
        self,
        indexer: PoemsIndexer,
        model_name: str = config.OLLAMA_MODEL,
        ollama_url: str = config.OLLAMA_URL,
    ):
        self.indexer = indexer
        self.model_name = model_name
        self.ollama_url = ollama_url

    def parse_metadata(self, user_query: str) -> Dict[str, Any]:
        """
        Extract metadata using AnalysisTemplate schema.
        """
        print("🔍 Parsing query with structured analysis...")
        
        # Get the schema from AnalysisTemplate
        schema = AnalysisTemplate.ollama_format()
        
        prompt = f"""
        Analyze the following user query about Arabic poetry.
        Extract all relevant metadata, emotions, and preferences.
        
        User Query: "{user_query}"
        
        Respond ONLY with valid JSON matching the schema.
        """

        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model_name,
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
            "query_summary": data.get("query_summary", original_query),
            "full_analysis": data  # Keep the full rich analysis for scoring
        }

        # Map Poet (name_mentioned)
        poet_name = data.get("name_mentioned")
        if poet_name and poet_name.lower() not in ["null", "none", ""]:
            found_poet = self.indexer.find_poet(poet_name)
            if found_poet:
                result["poet"] = found_poet
                result["poet_found"] = True
            else:
                result["poet"] = poet_name
                result["poet_found"] = False

        # Map Meter (preferred_bahr)
        meter = data.get("preferred_bahr")
        if meter and meter not in ["أيّهما", "غير محدد"]:
            # Try to find exact meter name in index
            found_meter = self.indexer.find_meter(meter)
            if found_meter:
                result["meter"] = found_meter

        # Map Era (era_preference)
        era = data.get("era_preference")
        if era and era not in ["أيّهما", "غير محدد"]:
            # Map LLM era names to dataset era names if needed
            # For now, try direct lookup
            found_era = self.indexer.find_era(era)
            if found_era:
                result["era"] = found_era

        # Map Type (poem_categories)
        categories = data.get("poem_categories", [])
        if categories and categories[0] != "غير محدد":
            # Just take the first one for strict filtering
            # In Phase 3 we can support multi-category filtering
            found_type = self.indexer.find_type(categories[0])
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
