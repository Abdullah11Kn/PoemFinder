"""
Build Full Index Script
Indexes the entire 2M+ dataset into ChromaDB and persists the BM25 index.
"""
import os
import sys
import time
import pickle
import pandas as pd
import polars as pl
from rank_bm25 import BM25Okapi
from tqdm import tqdm

import config
from data_manager import data_manager
from embeddings import SemanticSearchEngine

def build_bm25_index():
    """Build and save BM25 index for all poems."""
    print("\n" + "="*50)
    print("📚 BUILDING BM25 INDEX")
    print("="*50)
    
    if config.BM25_INDEX_PATH.exists():
        print(f"⚠️  BM25 index already exists at {config.BM25_INDEX_PATH}")
        choice = input("Overwrite? (y/n): ").lower()
        if choice != 'y':
            return

    print("Loading data via DataManager...")
    df = data_manager.df
    print(f"Loaded {len(df)} poems")

    print("Preparing text for BM25...")
    # Efficient concatenation with Polars
    texts_series = (
        df['first_hemistich'].fill_null("") + " " + 
        df['second_hemistich'].fill_null("")
    )
    
    # Tokenize with Arabic normalization
    print("Tokenizing with Arabic normalization...")
    from arabic_utils import normalize_arabic
    
    # Define tokenizer function
    def arabic_tokenizer(text):
        return normalize_arabic(text).split()

    tokenized_corpus = [arabic_tokenizer(t) for t in tqdm(texts_series.to_list(), desc="Tokenizing")]

    print("Building BM25 object...")
    bm25 = BM25Okapi(tokenized_corpus)

    print(f"Saving to {config.BM25_INDEX_PATH}...")
    with open(config.BM25_INDEX_PATH, 'wb') as f:
        pickle.dump(bm25, f)
    
    print("✅ BM25 index built and saved!")

def build_chroma_index(batch_size=500, limit=None):
    """Index all poems into ChromaDB."""
    print("\n" + "="*50)
    print("🧠 BUILDING CHROMA EMBEDDINGS")
    print("="*50)

    engine = SemanticSearchEngine(db_path=str(config.CHROMA_DB_PATH))
    
    # Get data as Pandas for compatibility with existing indexing logic
    # (or update indexing logic to use Polars, but Pandas is fine for batching)
    print("Converting Polars to Pandas for batch processing...")
    
    if limit:
        print(f"⚠️  Limiting to first {limit} poems for testing")
        df_pd = data_manager.df.head(limit).to_pandas()
    else:
        df_pd = data_manager.df.to_pandas()

    # Ensure ID column exists and matches index if missing
    if 'poem_id' not in df_pd.columns:
        df_pd['poem_id'] = df_pd.index

    print(f"Starting indexing of {len(df_pd)} poems...")
    start_time = time.time()
    
    engine.index_poems(df_pd, batch_size=batch_size, clear_existing=True)
    
    duration = time.time() - start_time
    print(f"✅ Indexing complete in {duration/60:.1f} minutes")

def main():
    print("🚀 FULL INDEX BUILDER")
    print("1. Build BM25 Index (Fast)")
    print("2. Build Chroma Embeddings (Slow - Hours)")
    print("3. Build Both")
    
    if len(sys.argv) > 1:
        choice = sys.argv[1]
    else:
        choice = input("Select option (1/2/3): ")

    if choice in ['1', '3']:
        build_bm25_index()
    
    if choice in ['2', '3']:
        # Check for limit flag for testing
        limit = None
        if len(sys.argv) > 2:
            try:
                limit = int(sys.argv[2])
            except:
                pass
        
        build_chroma_index(limit=limit)

if __name__ == "__main__":
    main()
