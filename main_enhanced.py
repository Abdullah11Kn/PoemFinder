#!/usr/bin/env python3
"""
PoemFinder - COMPLETE INTEGRATION
Three-Phase Pipeline with Semantic + Hybrid Search

Phase 1: Query Input
Phase 2: LLM Analysis (ALLaM) - Metadata + Emotional Analysis
Phase 3: Hybrid Retrieval - Hard Filtering + Vector Search + Keyword Boost
"""

import json
import sys
from typing import Dict, List, Optional
import pandas as pd
import config

# Try to import optional semantic modules
try:
    from hybrid_search import HybridSearchEngine
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False
    print("⚠️  Warning: Semantic modules not available. Using traditional search only.")

from csv_indexer import PoemsIndexer
from query_parser import QueryParser


class EnhancedPoemFinder:
    """
    Complete PoemFinder with optional semantic + hybrid search.
    Falls back to traditional search if semantic modules unavailable.
    """

    def __init__(
        self,
        dataset_path: str = config.DATASET_PATH,
        ollama_model: str = config.OLLAMA_MODEL,
        ollama_url: str = config.OLLAMA_URL,
        semantic_db_path: str = config.CHROMA_DB_PATH,
        use_semantic: bool = True,
    ):
        print("=" * 70)
        print("🚀 INITIALIZING POEMFINDER - COMPLETE PIPELINE")
        print("=" * 70)

        self.dataset_path = dataset_path
        self.use_semantic = use_semantic and SEMANTIC_AVAILABLE

        # Initialize traditional components
        print("\n📊 Initializing traditional search components...")
        self.indexer = PoemsIndexer(dataset_path)
        self.parser = QueryParser(self.indexer, ollama_model, ollama_url)

        # Initialize semantic components if available
        if self.use_semantic:
            print("🧠 Initializing semantic/hybrid search components...")
            try:
                self.hybrid_engine = HybridSearchEngine(
                    csv_path=dataset_path,
                    semantic_db_path=semantic_db_path,
                    enable_bm25=True
                )
                print("✅ Semantic search ready")
            except Exception as e:
                print(f"⚠️  Semantic initialization failed: {e}")
                print("   Falling back to traditional search")
                self.use_semantic = False
                self.hybrid_engine = None
        else:
            self.hybrid_engine = None

        print("\n✅ PoemFinder initialized successfully!")

    def process_query(
        self,
        user_query: str,
        top_k: int = 5,
        use_hybrid: bool = True
    ) -> Dict:
        """
        Process query through complete pipeline.
        """
        use_hybrid = use_hybrid and self.use_semantic

        # STAGE 1: Analysis (Common for both pipelines)
        print("\n📝 PHASE 1: Query Analysis")
        print("-" * 70)
        metadata = self.parser.parse_metadata(user_query)
        
        if use_hybrid:
            return self._process_hybrid(user_query, metadata, top_k)
        else:
            return self._process_traditional(user_query, metadata, top_k)

    def _process_traditional(self, user_query: str, metadata: Dict, top_k: int) -> Dict:
        """Traditional pipeline with keyword scoring."""
        print("\n" + "=" * 70)
        print("🎯 TRADITIONAL PIPELINE")
        print("=" * 70)

        # Filter
        print("\n📊 Filtering Poems...")
        filtered_df = self.indexer.filter_poems(
            poet=metadata.get("poet"),
            meter=metadata.get("meter"),
            era=metadata.get("era"),
            poem_type=metadata.get("type"),
        )

        if len(filtered_df) == 0:
            return {
                "status": "no_matches",
                "message": "لا توجد قصائد تطابق المعايير"
            }

        print(f"✅ Filtered to {len(filtered_df)} poems")

        # Score using keywords from analysis
        print("\n⚖️  Scoring Candidates...")
        full_analysis = metadata.get("full_analysis", {})
        keywords = full_analysis.get("keywords", [])
        
        scored_poems = self._score_poems_keyword(filtered_df, keywords)
        poems = scored_poems[:top_k]

        return {
            "status": "success",
            "pipeline": "traditional",
            "user_query": user_query,
            "metadata": metadata,
            "poems": poems,
            "poem_count": len(poems),
            "total_candidates": len(filtered_df),
        }

    def _process_hybrid(self, user_query: str, metadata: Dict, top_k: int) -> Dict:
        """Hybrid pipeline using embeddings."""
        print("\n" + "=" * 70)
        print("🎯 HYBRID PIPELINE")
        print("=" * 70)

        # Prepare LLM output for hybrid engine
        full_analysis = metadata.get("full_analysis", {})
        
        llm_output = {
            'user_query': user_query,
            'search_query': full_analysis.get('embedding_prompt', user_query), # Use optimized prompt
            'era_preference': metadata.get('era', 'Any'),
            'poetic_theme': metadata.get('type'),
            'keywords': full_analysis.get('keywords', []),
            'emotions': full_analysis.get('emotions', []),
            'tone': full_analysis.get('tone')
        }

        print("\n🔍 Hybrid Retrieval...")
        try:
            poems = self.hybrid_engine.search(
                llm_output=llm_output,
                top_k=top_k,
                alpha=0.6  # 60% semantic, 40% keyword
            )

            return {
                "status": "success",
                "pipeline": "hybrid",
                "user_query": user_query,
                "llm_output": llm_output,
                "poems": poems,
                "poem_count": len(poems),
            }
        except Exception as e:
            print(f"⚠️  Hybrid search failed: {e}")
            return self._process_traditional(user_query, metadata, top_k)

    def _score_poems_keyword(self, poems_df: pd.DataFrame, keywords: List[str]) -> List[Dict]:
        """
        Score poems based on keyword overlap (Traditional fallback).
        """
        if not keywords:
            return poems_df.head(10).to_dict("records")

        # Simple keyword scoring
        def calculate_score(row):
            score = 0
            text = f"{row.get('first_hemistich', '')} {row.get('second_hemistich', '')}"
            for kw in keywords:
                if kw in text:
                    score += 1
            return score

        # Work on a copy
        df = poems_df.copy()
        df['keyword_score'] = df.apply(calculate_score, axis=1)
        
        # Sort by score
        df = df.sort_values('keyword_score', ascending=False)
        
        return df.to_dict("records")

    def display_results(self, result: Dict):
        """Display formatted results."""
        if result.get("status") != "success":
            print(f"\n❌ {result.get('message', 'Error')}")
            return

        print("\n" + "=" * 70)
        print("📜 RESULTS")
        print("=" * 70)

        poems = result.get("poems", [])
        for idx, poem in enumerate(poems, 1):
            print(f"\n{idx}. {poem.get('first_hemistich', 'N/A')}")
            print(f"   Poet: {poem.get('poet', 'Unknown')}")
            if poem.get('second_hemistich'):
                print(f"   {poem.get('second_hemistich')}")

            # Show scores
            if 'similarity_score' in poem:
                print(f"   Semantic: {poem['similarity_score']:.1%}")
            if 'bm25_score' in poem:
                print(f"   Keyword: {poem['bm25_score']:.1%}")
            if 'keyword_score' in poem:
                print(f"   Keyword Match: {poem['keyword_score']}")

        print("\n" + "=" * 70)
        print(f"Pipeline: {result.get('pipeline', 'unknown').upper()}")
        print(f"Results: {result['poem_count']} poems")
        print("=" * 70)


def main():
    """Main entry point."""
    test_query = "أبحث عن قصيدة عن الحنين والذكريات"
    if len(sys.argv) > 1:
        test_query = sys.argv[1]

    print(f"\n📝 Query: {test_query}\n")

    finder = EnhancedPoemFinder(use_semantic=True)
    result = finder.process_query(test_query, top_k=5, use_hybrid=True)
    finder.display_results(result)


if __name__ == "__main__":
    main()
