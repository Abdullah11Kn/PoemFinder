#!/usr/bin/env python3
"""
PoemFinder - COMPLETE INTEGRATION
Three-Phase Pipeline with Semantic + Hybrid Search

Phase 1: Query Input
Phase 2: LLM Analysis (ALLaM) - Metadata + Emotional Analysis
Phase 3: Hybrid Retrieval - Hard Filtering + Vector Search + Keyword Boost
"""

import sys
import os
import logging
import time
from typing import List, Dict, Optional
import pandas as pd
import polars as pl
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
        
        # Enable A/B testing with qwen3:8b
        comparison_models = ['qwen3:8b', 'gpt-oss:120b-cloud']  # Add more models here if needed
        self.parser = QueryParser(
            self.indexer, 
            ollama_model, 
            ollama_url,
            comparison_models=comparison_models
        )
        self.use_comparison = False  # Disabled - use only user-selected model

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
        use_hybrid: bool = True,
        preferred_model: str = None
    ) -> Dict:
        """
        Process query through complete pipeline.
        """
        start_time = time.time()
        print("\n" + "=" * 70)
        print("🚀 STARTING SEARCH PIPELINE")
        print("-" * 70)
        use_hybrid = use_hybrid and self.use_semantic

        # STAGE 1: Analysis (Common for both pipelines)
        print("\n📝 PHASE 1: Query Analysis")
        print("-" * 70)
        print(f"User Query: '{user_query}'")
        
        # 2. Parse Query (LLM)
        print("\n🧠 Analyzing Query with LLM...")
        analysis_start = time.time()
        metadata = self.parser.parse_metadata(user_query, use_comparison=self.use_comparison, preferred_model=preferred_model)
        
        # Get Raw Answer (Parallel or sequential)
        print("\n💬 Getting Raw Answer...")
        # The instruction implies `model_name` but `preferred_model` is the parameter here.
        # Assuming `preferred_model` should be passed if available, otherwise default.
        raw_answer = self.parser.get_raw_answer(user_query, model_name=preferred_model if preferred_model else self.parser.ollama_model)
        
        analysis_duration = time.time() - analysis_start
        print(f"✅ Analysis complete in {analysis_duration:.2f}s")
        
        # Check if comparison mode is active
        if metadata.get('comparison_mode'):
            self._display_comparison(metadata)
        else:
            self._display_single_extraction(metadata)
        
        # 3. Search Pipeline
        result = {}
        if use_hybrid: # Use the `use_hybrid` flag determined earlier
            result = self._process_hybrid(user_query, metadata, top_k)
        else:
            result = self._process_traditional(user_query, metadata, top_k)
            
        # Add raw answer to result
        result['raw_answer'] = raw_answer
        
        total_duration = time.time() - start_time
        result['execution_time'] = total_duration
        
        print(f"\n🏁 Total execution time: {total_duration:.2f}s")
        return result # Return the result dictionary
    
    def _display_comparison(self, metadata: Dict):
        """Display side-by-side comparison of multiple models."""
        models_data = metadata.get('models', {})
        
        print("\n" + "=" * 70)
        print("🔬 MODEL COMPARISON")
        print("=" * 70)
        
        for model_name, model_result in models_data.items():
            full_analysis = model_result.get('full_analysis', {})
            
            print(f"\n📊 {model_name.upper()}:")
            print("   " + "-" * 60)
            print(f"   Poet:      {model_result.get('poet') or '(not extracted)'}")
            print(f"   Era:       {model_result.get('era') or '(not extracted)'}")
            print(f"   Meter:     {model_result.get('meter') or '(not extracted)'}")
            print(f"   Type:      {model_result.get('type') or '(not extracted)'}")
            print(f"   Rhyme:     {model_result.get('rhyme') or '(not extracted)'}")
            print(f"   Keywords:  {', '.join(full_analysis.get('keywords', [])) or '(none)'}")
            print(f"   Emotions:  {', '.join(full_analysis.get('emotions', [])) or '(none)'}")
            print(f"   Tone:      {full_analysis.get('tone') or '(none)'}")
        
        print("\n" + "=" * 70)
        print("💡 Using primary model results for search")
        print("=" * 70)
        
        # Show index mapping for primary model
        self._display_index_mapping(metadata)
    
    def _display_single_extraction(self, metadata: Dict):
        """Display results from single model (original behavior)."""
        # Display what the LLM extracted
        print("\n🧠 LLM Extraction Results:")
        full_analysis = metadata.get('full_analysis', {})
        print(f"   Poet:      {metadata.get('poet') or '(not extracted)'}")
        print(f"   Era:       {metadata.get('era') or '(not extracted)'}")
        print(f"   Meter:     {metadata.get('meter') or '(not extracted)'}")
        print(f"   Type:      {metadata.get('type') or '(not extracted)'}")
        print(f"   Rhyme:     {metadata.get('rhyme') or '(not extracted)'}")
        print(f"   Keywords:  {', '.join(full_analysis.get('keywords', [])) or '(none)'}")
        print(f"   Emotions:  {', '.join(full_analysis.get('emotions', [])) or '(none)'}")
        print(f"   Tone:      {full_analysis.get('tone') or '(none)'}")
        
        self._display_index_mapping(metadata)
    
    def _display_index_mapping(self, metadata: Dict):
        """Display index mapping status."""
        print("\n🔍 Index Mapping Status:")
        if metadata.get('poet'):
            found_poet = metadata.get('poet_found', True)
            status = "✅ Found" if found_poet else "⚠️  Not in index (will be ignored)"
            print(f"   Poet: {status}")
        if metadata.get('era'):
            print(f"   Era: ✅ Mapped to '{metadata.get('era')}'")
        if metadata.get('meter'):
            print(f"   Meter: ✅ Mapped to '{metadata.get('meter')}'")
        if metadata.get('type'):
            print(f"   Type: ✅ Mapped to '{metadata.get('type')}'")
        if metadata.get('rhyme'):
            print(f"   Rhyme: ✅ Mapped to '{metadata.get('rhyme')}'")

    def _process_traditional(self, user_query: str, metadata: Dict, top_k: int) -> Dict:
        """Traditional pipeline with keyword scoring."""
        print("\n" + "=" * 70)
        print("🎯 TRADITIONAL PIPELINE")
        print("=" * 70)

        # Filter
        print("\n📊 Filtering Poems...")
        print(f"   Applying filters:")
        if metadata.get("poet"):
            print(f"      Poet = '{metadata.get('poet')}'")
        if metadata.get("meter"):
            print(f"      Meter = '{metadata.get('meter')}'")
        if metadata.get("era"):
            print(f"      Era = '{metadata.get('era')}'")
        if metadata.get("type"):
            print(f"      Type = '{metadata.get('type')}'")
        
        filtered_df = self.indexer.filter_poems(
            poet=metadata.get("poet"),
            meter=metadata.get("meter"),
            era=metadata.get("era"),
            poem_type=metadata.get("type"),
        )

        if len(filtered_df) == 0:
            print("\n⚠️  No poems match the filters!")
            print("   Possible reasons:")
            if metadata.get("poet"):
                print(f"      - Poet '{metadata.get('poet')}' might have no poems in dataset")
            if metadata.get("meter"):
                print(f"      - Meter '{metadata.get('meter')}' might be too restrictive")
            print("   Try a broader query or check spelling.")
            return {
                "status": "no_matches",
                "message": "لا توجد قصائد تطابق المعايير"
            }

        print(f"\n✅ After filtering: {len(filtered_df)} poems")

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
            'poet': metadata.get('poet'),
            'poetic_theme': metadata.get('type'),
            'rhyme': metadata.get('rhyme'),
            'keywords': full_analysis.get('keywords', []),
            'emotions': full_analysis.get('emotions', []),
            'tone': full_analysis.get('tone')
        }

        # Extract alpha from LLM analysis, default to 0.6 if not found
        alpha = full_analysis.get('alpha', 0.6)

        print("\n🔍 Hybrid Retrieval...")
        print(f"   Search Query: '{llm_output['search_query']}'")
        print(f"   Filters: Poet={llm_output.get('poet') or 'Any'}, Era={llm_output.get('era_preference')}, Type={llm_output.get('poetic_theme') or 'Any'}")
        print(f"   Alpha: {alpha} (Dynamic from LLM)")
        
        try:
            poems = self.hybrid_engine.search(
                llm_output=llm_output,
                top_k=top_k,
                alpha=alpha
            )
            
            print(f"\n✅ Found {len(poems)} results")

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
        """Display formatted results with full poem text."""
        if result.get("status") != "success":
            print(f"\n❌ {result.get('message', 'Error')}")
            return

        print("\n" + "=" * 70)
        print("📜 RESULTS")
        print("=" * 70)

        poems = result.get("poems", [])
        
        # Get the full dataframe for lookups
        df = self.indexer.df

        for idx, poem in enumerate(poems, 1):
            # Get basic info
            poet = poem.get('poet', 'Unknown')
            title = poem.get('poem_title')
            link = poem.get('link')
            
            # If we don't have a title in the result (traditional search might not return it), 
            # try to find it or just use the first hemistich
            if not title and 'poem_id' in poem:
                 pass

            print(f"\n{idx}. {title or 'Untitled'}")
            print(f"   Poet: {poet}")
            print(f"   Era:  {poem.get('era', 'Unknown')}")
            
            # Fetch full verses
            try:
                verses_df = None
                if link:
                    verses_df = df.filter(pl.col("link") == link)
                elif title and poet:
                    verses_df = df.filter(
                        (pl.col("poem_title") == title) & 
                        (pl.col("poet") == poet)
                    )
                
                if verses_df is not None and not verses_df.is_empty():
                    count = len(verses_df)
                    print(f"   (Full Poem: {count} verses)")
                    print("   " + "-" * 30)
                    
                    # Collect verses
                    verses = verses_df.select(['first_hemistich', 'second_hemistich']).to_dicts()
                    
                    # Highlight the matched verse if possible
                    matched_first = poem.get('first_hemistich', '')
                    
                    for i, v in enumerate(verses):
                        first = v.get('first_hemistich') or ''
                        second = v.get('second_hemistich') or ''
                        
                        # Simple marker for the matched verse
                        marker = "⭐" if first == matched_first else "  "
                        
                        # Limit display for very long poems?
                        if i >= 10 and count > 15:
                            print(f"   ... ({count - 10} more verses) ...")
                            break
                            
                        print(f" {marker} {first} ... {second}")
                else:
                    # Fallback if lookup fails
                    print(f"   {poem.get('first_hemistich', '')} ... {poem.get('second_hemistich', '')}")

            except Exception as e:
                print(f"   (Could not load full text: {e})")
                print(f"   {poem.get('first_hemistich', '')} ... {poem.get('second_hemistich', '')}")

            # Show scores
            scores = []
            if 'similarity_score' in poem:
                scores.append(f"Semantic: {poem['similarity_score']:.1%}")
            if 'bm25_score' in poem:
                scores.append(f"Keyword: {poem['bm25_score']:.1%}")
            
            if scores:
                print(f"   [{' | '.join(scores)}]")

        print("\n" + "=" * 70)
        print(f"Pipeline: {result.get('pipeline', 'unknown').upper()}")
        print("=" * 70)


def main():
    """Main entry point with interactive loop."""
    
    print("\n✨ Welcome to PoemFinder Interactive ✨")
    print("Type 'q' or 'quit' to exit.")
    
    finder = EnhancedPoemFinder(use_semantic=True)

    while True:
        try:
            print("\n" + "-" * 50)
            query = input("🔎 Enter your search query: ").strip()
            
            if query.lower() in ['q', 'quit', 'exit']:
                print("👋 Goodbye!")
                break
            
            if not query:
                continue

            result = finder.process_query(query, top_k=5, use_hybrid=True)
            finder.display_results(result)
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
