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
from arabic_utils import normalize_arabic
import config
import polars as pl
import logging

# Configure logging
logger = logging.getLogger(__name__)

class HybridSearchEngine:
    """
    Hybrid search engine combining hard filtering, vector search, and keyword boosting.
    """
    
    # Search Parameters
    DEFAULT_ALPHA = 0.6          # Weight for vector score (1-alpha for BM25)
    FETCH_MULTIPLIER = 10        # Fetch more vector results to allow for grouping
    SIMILARITY_THRESHOLD = 0.8   # Minimum similarity score
    BM25_TOP_K = 100             # Number of BM25 results to re-rank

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
        logger.info("Connecting to DataManager...")
        self.df = data_manager.df  # Polars DataFrame
        
        # Initialize semantic search engine
        logger.info("Initializing semantic search engine...")
        self.semantic_engine = SemanticSearchEngine(db_path=semantic_db_path)

        # Initialize BM25 if enabled
        self.enable_bm25 = enable_bm25
        self.bm25 = None
        if enable_bm25:
            logger.info("Initializing BM25 for keyword boosting...")
            self._initialize_bm25()

    def _initialize_bm25(self):
        """Initialize BM25 index from disk or build from scratch."""
        import pickle
        
        # Try loading from disk first
        # Try loading from disk first
        if config.BM25_INDEX_PATH.exists():
            logger.info(f"Loading pre-computed BM25 index from {config.BM25_INDEX_PATH}...")
            try:
                with open(config.BM25_INDEX_PATH, 'rb') as f:
                    self.bm25 = pickle.load(f)
                
                # Optimization: Don't rebuild texts if not needed
                # BM25Okapi stores doc_len and doc_freqs internally
                self.poem_texts = [] 
                
                logger.info(f"BM25 loaded successfully ({self.bm25.corpus_size} docs)")
                return
            except Exception as e:
                logger.warning(f"Failed to load BM25 index: {e}")
                logger.info("Falling back to building from scratch...")

        if len(self.df) == 0:
            logger.warning("No poems loaded for BM25 initialization")
            self.bm25 = None
            self.poem_texts = []
            return

        # Combine both hemistichs for BM25
        # Using Polars for speed
        logger.info("Building BM25 index (this might take a moment)...")
        
        # Efficiently concatenate columns in Polars
        texts_series = (
            self.df['first_hemistich'].fill_null("") + " " + 
            self.df['second_hemistich'].fill_null("")
        )
        
        # Convert to list of tokens
        # TODO: Use a proper Arabic tokenizer later
        self.poem_texts = [t.split() for t in texts_series.to_list()]
        
        self.bm25 = BM25Okapi(self.poem_texts)
        logger.info(f"BM25 index built for {len(self.poem_texts)} poems")


    def _group_results_by_poem(self, results: List[Dict], top_k: int) -> List[Dict]:
        """
        Group verse-level results into unique poems.
        Uses 'link' as the primary key, falling back to 'poet' + 'poem_title' (if available) or just 'poet'.
        """
        grouped = {}
        
        for res in results:
            # Determine unique key for the poem
            # We need to fetch the 'link' or 'poem_title' from the dataframe if not in result
            # The result 'data' usually comes from Chroma metadata which might not have 'link'
            # But we can look it up using poem_id
            
            poem_id = res.get('poem_id')
            if not poem_id: continue
            
            # Look up full metadata from DataManager to get grouping key
            # We can do this efficiently? 
            # Or just rely on what we have? Chroma metadata has 'poet', 'meter', 'era'.
            # It might NOT have 'link'.
            
            # Let's try to get 'link' from DataManager
            # This might be slow for many results, but for 50-100 it's fine.
            try:
                # Assuming poem_id is the row index
                pid = int(str(poem_id).replace('poem_', ''))
                row = self.df.row(pid, named=True)
                link = row.get('link')
                title = row.get('poem_title')
                poet = row.get('poet')
                
                # Create a unique key
                if link:
                    key = link
                elif title and poet:
                    key = f"{poet}_{title}"
                else:
                    # Fallback: treat as unique if we can't group
                    key = f"poem_{pid}"
                    
                # Add to group
                if key not in grouped:
                    grouped[key] = {
                        'best_score': res.get('combined_score', res.get('similarity_score', 0)),
                        'best_verse': res,
                        'all_verses': [res],
                        'poem_info': row # Store full row info
                    }
                else:
                    # Update best score if this verse is better
                    score = res.get('combined_score', res.get('similarity_score', 0))
                    if score > grouped[key]['best_score']:
                        grouped[key]['best_score'] = score
                        grouped[key]['best_verse'] = res
                    grouped[key]['all_verses'].append(res)
                    
            except Exception as e:
                # If lookup fails, just treat as individual result
                pass

        # Convert groups back to list, sorted by best score
        unique_poems = sorted(
            grouped.values(),
            key=lambda x: x['best_score'],
            reverse=True
        )
        
        # Return the best verse for each poem, but enriched with poem info
        final_output = []
        for item in unique_poems[:top_k]:
            best = item['best_verse']
            # Inject grouping info so UI knows this is a poem representative
            best['group_count'] = len(item['all_verses'])
            best['link'] = item['poem_info'].get('link')
            best['poem_title'] = item['poem_info'].get('poem_title')
            best['البحر'] = item['poem_info'].get('البحر')
            best['قافية'] = item['poem_info'].get('قافية')
            best['type_ar'] = item['poem_info'].get('type_ar')
            final_output.append(best)
            

        return final_output

    def _validate_llm_output(self, llm_output: Dict) -> Dict:
        """
        Validate and sanitize LLM output to prevent crashes from malformed data.
        
        Args:
            llm_output: Raw LLM output dictionary
            
        Returns:
            Sanitized dictionary with safe defaults
        """
        if not llm_output or not isinstance(llm_output, dict):
            logger.warning("Invalid LLM output: not a dictionary. Using defaults.")
            llm_output = {}
        
        validated = {
            'search_query': str(llm_output.get('search_query', '')).strip(),
            'era_preference': (llm_output.get('era_preference') or 'Any').strip(),
            'poet': llm_output.get('poet'),  # Can be None
            'poetic_theme': llm_output.get('poetic_theme'),  # Can be None
            'rhyme': llm_output.get('rhyme'),  # Can be None
            'keywords': llm_output.get('keywords', []),
            'meter': llm_output.get('meter'),  # Can be None
        }
        
        # Ensure keywords is a list
        if not isinstance(validated['keywords'], list):
            validated['keywords'] = []
            
        # Sanitize string values
        for key in ['poet', 'poetic_theme', 'rhyme', 'meter']:
            if validated[key] is not None:
                validated[key] = str(validated[key]).strip()
                if not validated[key]:  # Empty string after strip
                    validated[key] = None
                    
        logger.debug(f"Validated LLM output: {validated}")
        return validated

    def search(
        self,
        llm_output: Dict,
        top_k: int = 5,
        alpha: float = None  # Use class default if not specified
    ) -> List[Dict]:
        """Hybrid search using LLM output."""
        # Use class default for alpha
        if alpha is None:
            alpha = self.DEFAULT_ALPHA
            
        # Validate LLM output
        llm_output = self._validate_llm_output(llm_output)
        
        logger.info("=" * 70)
        logger.info("HYBRID SEARCH - THREE STAGES")
        logger.info("=" * 70)

        search_query = llm_output['search_query']
        era_preference = llm_output['era_preference']
        poet_preference = llm_output['poet']
        poetic_theme = llm_output['poetic_theme']
        rhyme_preference = llm_output['rhyme']
        keywords = llm_output['keywords']


        # STEP A: Hard Filtering
        logger.info("STEP A: Hard Filtering")
        logger.info("-" * 70)

        # Use DataManager's filter (returns Polars DF)
        filters = {}
        if era_preference and era_preference.lower() != 'any':
            filters['era'] = era_preference
        
        if poet_preference:
            filters['poet'] = poet_preference
            
        if rhyme_preference:
            filters['قافية'] = rhyme_preference
        
        filtered_df = data_manager.filter_poems(filters)
        logger.info(f"After filtering: {len(filtered_df)} poems")

        if len(filtered_df) == 0:
            logger.warning("No poems match filter criteria")
            return []

        # STEP B: Vector Search
        logger.info("STEP B: Vector Search")
        logger.info("-" * 70)

        where_filter = self._build_chroma_filter(era_preference, poetic_theme, poet_preference)

        # Fetch MORE candidates to allow for grouping
        # If user wants top 5 poems, we might need 50 verses to find 5 unique poems
        fetch_k = top_k * self.FETCH_MULTIPLIER 
        
        vector_results = self.semantic_engine.semantic_search(
            query=search_query,
            top_k=fetch_k,
            where_filter=where_filter
        )

        logger.info(f"Vector search returned: {len(vector_results)} candidates")

        # Post-filter vector results using filtered_df
        if len(filtered_df) < len(data_manager.df): 
            logger.info("Applying post-retrieval filtering (Rhyme/Metadata)...")
            valid_ids = set(filtered_df['poem_id'].to_list())
            
            filtered_results = []
            for res in vector_results:
                try:
                    pid = str(res['poem_id']) # Ensure string ID
                    if pid in valid_ids:
                        filtered_results.append(res)
                except:
                    pass
            
            logger.info(f"After post-filtering: {len(filtered_results)} candidates")
            vector_results = filtered_results

        # Fallback
        if len(vector_results) < top_k and len(filtered_df) > 0:
            needed = (top_k * 3) - len(vector_results) # Fetch enough for grouping
            if needed > 0:
                logger.warning(f"Vector search found only {len(vector_results)}. Filling from filtered set...")
                
                found_ids = set()
                for res in vector_results:
                    try:
                        found_ids.add(str(res['poem_id']))
                    except:
                        pass
                
                candidate_ids = [pid for pid in filtered_df['poem_id'].to_list() if str(pid) not in found_ids]
                
                if candidate_ids:
                    best_candidates = []
                    if self.enable_bm25 and self.bm25 and keywords:
                        logger.info("Ranking fallback candidates by BM25...")
                        # Use Arabic tokenizer for query
                        keyword_tokens = normalize_arabic(" ".join(keywords)).split()
                        
                        all_scores = self.bm25.get_scores(keyword_tokens)
                        candidate_scores = []
                        for pid in candidate_ids:
                            # Assuming pid maps to index directly for now (simplified)
                            # In reality, we need a map. For now, let's assume poem_id is index-based
                            try:
                                idx = int(str(pid).replace('poem_', ''))
                                if idx < len(all_scores):
                                    candidate_scores.append((pid, all_scores[idx]))
                            except:
                                pass
                        candidate_scores.sort(key=lambda x: x[1], reverse=True)
                        best_candidates = candidate_scores[:needed]
                    else:
                        logger.info("Taking random candidates from filtered set...")
                        import random
                        # Shuffle or sample to avoid always showing the same top rows
                        if len(candidate_ids) > needed:
                            selected_ids = random.sample(candidate_ids, needed)
                        else:
                            selected_ids = candidate_ids
                        best_candidates = [(pid, 0.0) for pid in selected_ids]
                    
                    target_ids = [c[0] for c in best_candidates]
                    fallback_rows = filtered_df.filter(pl.col('poem_id').is_in(target_ids))
                    
                    for row in fallback_rows.iter_rows(named=True):
                        res = {
                            'poem_id': str(row['poem_id']),
                            'id': str(row['poem_id']),
                            'poet': row.get('poet'),
                            'first_hemistich': row.get('first_hemistich'),
                            'second_hemistich': row.get('second_hemistich'),
                            'meter': row.get('meter'),
                            'era': row.get('era'),
                            'rhyme': row.get('rhyme'),
                            'قافية': row.get('قافية'),
                            'similarity_score': 0.1,
                            'fallback': True,
                            'combined_score': 0.1
                        }
                        vector_results.append(res)
                    logger.info(f"Added {len(fallback_rows)} fallback poems.")

        # STEP C: Keyword Boosting (BM25)
        logger.info("STEP C: Keyword Boosting")
        logger.info("-" * 70)
        
        final_results = self._apply_keyword_boost(
            vector_results, 
            keywords, 
            top_k=top_k * 2, # Rank more candidates before grouping
            alpha=alpha
        )
        
        # Group by poem
        grouped_results = self._group_results_by_poem(final_results, top_k)
        
        return grouped_results

    def _build_chroma_filter(self, era: str, theme: Optional[str], poet: Optional[str] = None) -> Optional[Dict]:
        """Build ChromaDB filter with validation."""
        filters = []
        
        # Validate and add era filter
        if era and isinstance(era, str) and era.strip().lower() not in ['any', '', 'none']:
            filters.append({"era": era.strip()})
        
        # Validate and add theme filter
        if theme and isinstance(theme, str) and theme.strip():
            filters.append({"poetic_theme": theme.strip()})

        # Validate and add poet filter
        if poet and isinstance(poet, str) and poet.strip():
            filters.append({"poet": poet.strip()})

        if not filters:
            return None
        if len(filters) == 1:
            return filters[0]
        return {"$and": filters}

    def _apply_keyword_boost(
        self,
        vector_results: List[Dict],
        keywords: List[str],
        top_k: int,
        alpha: float
    ) -> List[Dict]:
        """Apply BM25 keyword boosting to vector results with robust error handling."""
        # Edge case: No BM25 available
        if not self.bm25:
            logger.debug("BM25 not available, skipping keyword boost")
            return vector_results[:top_k]
        
        # Edge case: No results
        if not vector_results:
            logger.debug("No vector results to boost")
            return []
        
        # Edge case: No keywords
        if not keywords or not isinstance(keywords, list):
            logger.debug("No keywords provided, returning vector results only")
            return vector_results[:top_k]

        result_map = {}
        for result in vector_results:
            poem_id = result.get('poem_id')
            if not poem_id:
                continue  # Skip results without poem_id
                
            result_map[poem_id] = {
                'data': result,
                'vector_score': float(result.get('similarity_score', 0)),
                'bm25_score': 0.0,
                'combined_score': 0.0
            }

        # Edge case: All results filtered out
        if not result_map:
            logger.warning("All results missing poem_id")
            return []

        keyword_tokens = " ".join(str(k) for k in keywords if k).split()
        
        # Edge case: No valid keyword tokens
        if not keyword_tokens:
            logger.debug("No valid keyword tokens after processing")
            return vector_results[:top_k]

        # Compute BM25 scores with error handling
        for poem_id, scores in result_map.items():
            try:
                # Extract index from "poem_{index}" or use poem_id directly if it's an int
                idx = None
                if isinstance(poem_id, int):
                    idx = poem_id
                elif isinstance(poem_id, str):
                    idx_str = poem_id.replace('poem_', '')
                    if idx_str.isdigit():
                        idx = int(idx_str)
                
                if idx is not None and 0 <= idx < len(self.poem_texts):
                    bm25_scores = self.bm25.get_scores(keyword_tokens)
                    if idx < len(bm25_scores):
                        scores['bm25_score'] = float(bm25_scores[idx])
            except Exception as e:
                logger.debug(f"Failed to compute BM25 score for poem {poem_id}: {e}")
                continue  # Keep bm25_score as 0

        # Normalize BM25 scores
        max_bm25 = max((s['bm25_score'] for s in result_map.values()), default=0.0)
        if max_bm25 > 0:
            for s in result_map.values():
                s['bm25_score'] /= max_bm25

        # Combine scores
        for s in result_map.values():
            s['combined_score'] = alpha * s['vector_score'] + (1 - alpha) * s['bm25_score']

        # Sort and return top_k
        sorted_results = sorted(
            result_map.values(),
            key=lambda x: x['combined_score'],
            reverse=True
        )[:top_k]

        # Inject scores back into result data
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
