#!/usr/bin/env python3
"""
PoemFinder Main Pipeline - Two-Stage Retrieval
Stage 1: Extract & filter by CSV metadata (poet, meter, era, rhyme, type, gender)
Stage 2: Apply emotional/thematic analysis
"""

import json
import sys
from typing import List, Dict, Optional
import pandas as pd
import requests

from csv_indexer import PoemsIndexer
from query_parser import QueryParser
from feelings_analyzer import AnalysisTemplate


class PoemFinder:
    """Main orchestrator for two-stage poetry retrieval pipeline."""

    def __init__(
        self,
        dataset_path: str = "AraPoems_Dataset.csv",
        ollama_model: str = "iKhalid/ALLaM:7b",
        ollama_url: str = "http://localhost:11434",
    ):
        """
        Initialize PoemFinder with indexer and parser.

        Args:
            dataset_path: Path to the AraPoems_Dataset.csv file
            ollama_model: Name of the Ollama model
            ollama_url: URL of Ollama server
        """
        self.model_name = ollama_model
        self.ollama_url = ollama_url

        # Initialize indexer
        self.indexer = PoemsIndexer(dataset_path)

        # Initialize parser
        self.parser = QueryParser(self.indexer, ollama_model, ollama_url)

    def process_query(self, user_query: str, top_k: int = 5) -> Dict:
        """
        Full two-stage pipeline: Metadata Extraction → CSV Filtering → Emotional Analysis.

        Args:
            user_query: User's question in Arabic
            top_k: Number of poems to return

        Returns:
            Dictionary with results
        """
        print("=" * 70)
        print("🎯 Processing your query...")
        print("=" * 70)

        # ============================================================
        # STAGE 1: Extract metadata and filter CSV
        # ============================================================
        print("\n📊 STAGE 1: Extracting metadata...")
        print("-" * 70)

        metadata = self.parser.parse_metadata(user_query)

        # Check if poet was requested but not found
        if metadata.get("poet") and not metadata.get("poet_found"):
            print(f"❌ No poems found by '{metadata['poet']}' in the database")
            print("   Available poets include: المتنبي، أحمد شوقي، علي الجارم، وآخرون...")
            return {
                "status": "error",
                "message": f"شاعر '{metadata['poet']}' غير موجود في قاعدة البيانات",
            }

        # Filter poems by metadata
        filtered_df = self.indexer.filter_poems(
            poet=metadata.get("poet"),
            meter=metadata.get("meter"),
            submeter=metadata.get("submeter"),
            era=metadata.get("era"),
            rhyme=metadata.get("rhyme"),
            poem_type=metadata.get("type"),
            gender=metadata.get("gender"),
        )

        if len(filtered_df) == 0:
            print("⚠️  No poems match the specified criteria")
            return {
                "status": "no_matches",
                "message": "لا توجد قصائد تطابق المعايير المحددة",
            }

        print(f"✅ Metadata extracted: {self._format_metadata(metadata)}")
        print(f"✅ Filtered to {len(filtered_df)} poems matching criteria")

        # ============================================================
        # STAGE 2: Emotional analysis for ranking (AI stage)
        # ============================================================
        print("\n💭 STAGE 2: Analyzing emotions and themes...")
        print("-" * 70)

        # Get emotional analysis from LLM
        emotional_analysis = self._analyze_emotions(user_query)

        if not emotional_analysis:
            print("⚠️  Could not analyze emotions, using defaults")
            # Return top poems without emotional ranking
            poems = filtered_df.head(top_k).to_dict("records")
        else:
            # Score poems based on emotional match
            scored_poems = self._score_poems(filtered_df, emotional_analysis)
            poems = scored_poems[:top_k]

            print(f"✅ Emotions detected: {', '.join(emotional_analysis.get('emotions', [])[:3])}")
            print(f"✅ Tone: {emotional_analysis.get('tone', 'غير محدد')}")

        # ============================================================
        # Return Results
        # ============================================================
        return {
            "status": "success",
            "user_query": user_query,
            "metadata": metadata,
            "emotional_analysis": emotional_analysis,
            "poems": poems,
            "poem_count": len(poems),
            "total_match_count": len(filtered_df),
        }

    def _format_metadata(self, metadata: Dict) -> str:
        """Format metadata for display."""
        parts = []
        if metadata.get("poet"):
            parts.append(f"🎭 {metadata['poet']}")
        if metadata.get("meter"):
            parts.append(f"🎵 {metadata['meter']}")
        if metadata.get("era"):
            parts.append(f"📅 {metadata['era']}")
        if metadata.get("type"):
            parts.append(f"📖 {metadata['type']}")

        return " | ".join(parts) if parts else "بحث عام"

    def _analyze_emotions(self, user_query: str) -> Optional[Dict]:
        """
        Call LLM to analyze emotions (simpler than before).

        Args:
            user_query: User's query

        Returns:
            Dictionary with emotions, tone, etc.
        """
        prompt = f"""قم بتحليل السؤال التالي واستخرج المشاعر والموضوعات:

السؤال: "{user_query}"

أرجع JSON بهذا الشكل فقط:
{{
  "emotions": ["مشاعر", "من", "1-3"],
  "tone": "النبرة العامة",
  "themes": ["موضوع1", "موضوع2"],
  "keywords": ["كلمة1", "كلمة2", "كلمة3"]
}}"""

        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=60,
            )

            if response.status_code == 200:
                response_text = response.json().get("response", "")

                try:
                    start = response_text.find("{")
                    end = response_text.rfind("}") + 1
                    if start >= 0 and end > start:
                        return json.loads(response_text[start:end])
                except json.JSONDecodeError:
                    return None

        except Exception as e:
            print(f"⚠️  Could not analyze emotions: {e}")

        return None

    def _score_poems(self, poems_df: pd.DataFrame, emotional_analysis: Dict) -> List[Dict]:
        """
        Score poems using combined keyword + semantic matching algorithm.

        Args:
            poems_df: DataFrame of poems to score
            emotional_analysis: Emotional analysis from LLM with keywords, emotions, themes, tone

        Returns:
            List of poems sorted by combined score
        """
        keywords = emotional_analysis.get("keywords", [])
        emotions = emotional_analysis.get("emotions", [])
        themes = emotional_analysis.get("themes", [])
        tone = emotional_analysis.get("tone", "")

        scores = []
        for idx, poem in poems_df.iterrows():
            keyword_score = 0
            semantic_score = 0

            poem_text = str(poem).lower()

            # ============================================================
            # Algorithm 1: Keyword Matching (BM25-style)
            # ============================================================
            # Keywords are highest priority (user's explicit terms)
            for keyword in keywords:
                if keyword.lower() in poem_text:
                    keyword_score += 3  # Strong signal

            # ============================================================
            # Algorithm 2: Semantic/Emotional Matching
            # ============================================================
            # Emotions - mid priority
            for emotion in emotions:
                if emotion.lower() in poem_text:
                    semantic_score += 2

            # Themes - mid priority
            for theme in themes:
                if theme.lower() in poem_text:
                    semantic_score += 2

            # Tone - lower priority but helps
            if tone and tone.lower() in poem_text:
                semantic_score += 1

            # ============================================================
            # Combined Score: 70% keywords, 30% semantic
            # ============================================================
            # Weight keywords more heavily since they're explicit user terms
            total_score = (keyword_score * 0.7) + (semantic_score * 0.3)

            scores.append((idx, total_score, poem.to_dict()))

        # Sort by combined score descending
        scores.sort(key=lambda x: x[1], reverse=True)

        # Return as list of poem dicts (with scores for debugging)
        return [poem_dict for _, _, poem_dict in scores]


def display_results(result: Dict):
    """Display results nicely."""
    if result.get("status") == "error":
        print(f"\n❌ {result.get('message')}")
        return

    if result.get("status") == "no_matches":
        print(f"\n⚠️  {result.get('message')}")
        return

    print("\n" + "=" * 70)
    print("📖 RESULTS")
    print("=" * 70)

    print(f"\n📊 Matched: {result.get('total_match_count')} poems")
    print(f"🎯 Showing: {result.get('poem_count')} top results")

    poems = result.get("poems", [])
    if poems:
        print("\n" + "-" * 70)
        for i, poem in enumerate(poems, 1):
            print(f"\n{i}. {poem.get('poem_title', 'بدون عنوان')}")
            print(f"   📝 الشاعر: {poem.get('poet', 'غير معروف')}")
            print(f"   🎵 البحر: {poem.get('البحر', poem.get('meter', '?'))}")
            if poem.get("first_hemistich"):
                print(f"   📄 {poem.get('first_hemistich')[:80]}...")
            print()


def main():
    """Main entry point."""
    # Initialize the system
    finder = PoemFinder()

    print("\n" + "=" * 70)
    print("🎭 PoemFinder - Two-Stage Arabic Poetry Retrieval System")
    print("=" * 70)
    print("Type 'quit' to exit\n")

    while True:
        # Get user input
        user_input = input("📝 Enter your feeling or emotion (in Arabic): ").strip()

        if user_input.lower() in ["quit", "exit", "خروج"]:
            print("👋 Goodbye!")
            break

        if not user_input:
            print("⚠️  Please enter something\n")
            continue

        # Process query
        result = finder.process_query(user_input, top_k=5)

        # Display results
        display_results(result)

        print()


if __name__ == "__main__":
    main()
