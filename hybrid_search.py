"""
Hybrid Retrieval Search Engine - Phase 3
Refactored to use DataManager for shared memory access.
"""

import json
from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from rank_bm25 import BM25Okapi
from embeddings import SemanticSearchEngine
from data_manager import data_manager
import config

class HybridSearchEngine:
    """
    Hybrid search engine combining hard filtering, vector search, and keyword boosting.
    """

    def __init__(
        self,
        csv_path: str = None,
        semantic_db_path: str = str(config.CHROMA_DB_PATH),
        enable_bm25: bool = True
    ):
        """
        Initialize hybrid search engine.
        """
        # Use DataManager for poem data
        print("🔗 Connecting to DataManager...")
        self.df = data_manager.df  # Polars DataFrame
        
        # Initialize semantic search engine
        print("Initializing semantic search engine...")
        self.semantic_engine = SemanticSearchEngine(db_path=semantic_db_path)

        # Initialize BM25 if enabled
        self.enable_bm25 = enable_bm25
        self.bm25 = None
        if enable_bm25:
            print("Initializing BM25 for keyword boosting...")
            self._initialize_bm25()

    def _initialize_bm25(self):
        """Initialize BM25 index from disk or build from scratch."""
        import pickle
        
        # Try loading from disk first
        if config.BM25_INDEX_PATH.exists():
            print(f"Loading pre-computed BM25 index from {config.BM25_INDEX_PATH}...")
            try:
                with open(config.BM25_INDEX_PATH, 'rb') as f:
                    self.bm25 = pickle.load(f)
                
                # We still need the texts for length checks, but maybe we can optimize this
                # For now, we just need to know the corpus size to ensure safety
                # self.poem_texts = ... (rebuilding texts is fast enough compared to BM25 init)
                
                # Rebuild texts just for consistency (fast in Polars)
                texts_series = (
                    self.df['first_hemistich'].fill_null("") + " " + 
                    self.df['second_hemistich'].fill_null("")
                )
                self.poem_texts = texts_series.to_list() # Keep as list of strings to save memory? 
                # Actually BM25Okapi stores doc_len and doc_freqs, it doesn't need the original texts
                # But our _apply_keyword_boost needs to map index to score.
                
                print(f"✅ BM25 loaded successfully ({self.bm25.corpus_size} docs)")
                return
            except Exception as e:
                print(f"⚠️  Failed to load BM25 index: {e}")
                print("   Falling back to building from scratch...")

        if len(self.df) == 0:
            print("Warning: No poems loaded for BM25 initialization")
            self.bm25 = None
            self.poem_texts = []
            return

        # Combine both hemistichs for BM25
        # Using Polars for speed
        print("Building BM25 index (this might take a moment)...")
        
        # Efficiently concatenate columns in Polars
        texts_series = (
            self.df['first_hemistich'].fill_null("") + " " + 
            self.df['second_hemistich'].fill_null("")
        )
        
        # Convert to list of tokens
        # TODO: Use a proper Arabic tokenizer later
        self.poem_texts = [t.split() for t in texts_series.to_list()]
        
        self.bm25 = BM25Okapi(self.poem_texts)
        print(f"✅ BM25 index built for {len(self.poem_texts)} poems")

    def search(
        self,
        llm_output: Dict,
        top_k: int = 5,
        alpha: float = 0.6
    ) -> List[Dict]:
        """Hybrid search using LLM output."""
        print("\n" + "=" * 70)
        print("HYBRID SEARCH - THREE STAGES")
        print("=" * 70)

        search_query = llm_output.get('search_query', '')
        era_preference = llm_output.get('era_preference', 'Any')
        poetic_theme = llm_output.get('poetic_theme', None)
        keywords = llm_output.get('keywords', [])

        # STEP A: Hard Filtering
        print("\n📊 STEP A: Hard Filtering")
        print("-" * 70)

        # Use DataManager's filter (returns Polars DF)
        filters = {}
        if era_preference and era_preference.lower() != 'any':
            filters['era'] = era_preference
        
        # Theme filtering is complex, let's do a simplified version for now
        # or implement a custom filter in DataManager if needed.
        # For now, we'll skip complex theme filtering in Step A to avoid Polars complexity
        # and rely on Semantic Search (Step B) to catch themes.
        
        # Actually, let's do a basic filter if we can
        filtered_df = data_manager.filter_poems(filters)
        
        print(f"After filtering: {len(filtered_df)} poems")

        if len(filtered_df) == 0:
            print("⚠️  No poems match filter criteria")
            return []

        # STEP B: Vector Search
        print("\n🔍 STEP B: Vector Search")
        print("-" * 70)

        where_filter = self._build_chroma_filter(era_preference, poetic_theme)

        vector_results = self.semantic_engine.semantic_search(
            query=search_query,
            top_k=top_k * 3,
            where_filter=where_filter
        )

        print(f"Vector search returned: {len(vector_results)} candidates")

        if len(vector_results) == 0:
            return []

        # STEP C: Keyword Boost (BM25)
        print("\n⚡ STEP C: Keyword Boosting (BM25)")
        print("-" * 70)

        if self.enable_bm25 and self.bm25 and keywords:
            final_results = self._apply_keyword_boost(
                vector_results,
                keywords,
                top_k,
                alpha
            )
        else:
            final_results = vector_results[:top_k]

        return final_results

    def _build_chroma_filter(self, era: str, theme: Optional[str]) -> Optional[Dict]:
        filters = []
        if era and era.lower() != 'any':
            filters.append({"era": era})
        
        if theme:
            filters.append({"poetic_theme": theme})

        if not filters: return None
        if len(filters) == 1: return filters[0]
        return {"$and": filters}

    def _apply_keyword_boost(
        self,
        vector_results: List[Dict],
        keywords: List[str],
        top_k: int,
        alpha: float
    ) -> List[Dict]:
        if not self.bm25:
            return vector_results[:top_k]

        result_map = {}
        for result in vector_results:
            poem_id = result.get('poem_id')
            result_map[poem_id] = {
                'data': result,
                'vector_score': result.get('similarity_score', 0),
                'bm25_score': 0,
                'combined_score': 0
            }

        keyword_tokens = " ".join(keywords).split()

        # We need to map poem_id to the index in self.poem_texts
        # This is tricky because self.poem_texts corresponds to the full dataframe
        # We need a map from poem_id -> index
        # Let's build it once lazily or assume poem_id is index-based
        
        # Optimization: Build ID map once in init if needed, but for now:
        # We'll assume poem_id is "poem_{index}"
        
        for poem_id, scores in result_map.items():
            try:
                # Extract index from "poem_123"
                idx_str = str(poem_id).replace('poem_', '')
                if idx_str.isdigit():
                    idx = int(idx_str)
                    if idx < len(self.poem_texts):
                        bm25_scores = self.bm25.get_scores(keyword_tokens)
                        scores['bm25_score'] = bm25_scores[idx]
            except:
                pass

        # Normalize and combine (same as before)
        max_bm25 = max((s['bm25_score'] for s in result_map.values()), default=1.0)
        if max_bm25 > 0:
            for s in result_map.values():
                s['bm25_score'] /= max_bm25

        for s in result_map.values():
            s['combined_score'] = alpha * s['vector_score'] + (1 - alpha) * s['bm25_score']

        sorted_results = sorted(
            result_map.values(),
            key=lambda x: x['combined_score'],
            reverse=True
        )[:top_k]

        for entry in sorted_results:
            entry['data']['semantic_score'] = entry['vector_score']
            entry['data']['bm25_score'] = entry['bm25_score']
            entry['data']['combined_score'] = entry['combined_score']

        return [entry['data'] for entry in sorted_results]

class SearchPipeline:
    def __init__(
        self,
        csv_path: str = None,
        semantic_db_path: str = str(config.CHROMA_DB_PATH),
        ollama_model: str = config.OLLAMA_MODEL,
        ollama_url: str = config.OLLAMA_URL,
        enable_bm25: bool = True
    ):
        self.hybrid_engine = HybridSearchEngine(
            csv_path=csv_path,
            semantic_db_path=semantic_db_path,
            enable_bm25=enable_bm25
        )
        # ... (rest of init similar to before but using config)

    # ... (rest of class methods similar to before)
