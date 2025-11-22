"""
Semantic Embeddings Module - Multilingual E5 Large Model with ChromaDB
This module handles semantic search using pre-trained multilingual embeddings.
"""

import os
import json
from typing import List, Dict, Optional, Tuple
import numpy as np
import chromadb
from sentence_transformers import SentenceTransformer
import pandas as pd
import logging
from tqdm import tqdm
import config

# Configure logging
logger = logging.getLogger(__name__)


class SemanticSearchEngine:
    """Semantic search engine using ChromaDB and multilingual-e5-large embeddings."""

    def __init__(
        self,
        model_name: str = None,  # Will use config default
        db_path: str = "./chroma_db",
        collection_name: str = "poems"
    ):
        """
        Initialize the semantic search engine.

        Args:
            model_name: HuggingFace model ID (multilingual-e5-large)
            db_path: Path to ChromaDB persistent storage
            collection_name: Name of the ChromaDB collection
        """
        # Use config default if not specified
        if model_name is None:
            model_name = config.EMBEDDING_MODEL
            
        self.model_name = model_name
        self.db_path = db_path
        self.collection_name = collection_name

        # Initialize the embedding model
        logger.info(f"Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        logger.info(f"Model loaded. Embedding dimension: {self.model.get_sentence_embedding_dimension()}")

        # Initialize ChromaDB with persistent storage (new API)
        os.makedirs(db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path)

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def embed_text(self, text: str) -> np.ndarray:
        """
        Embed a single text using the multilingual-e5-large model.

        Args:
            text: Text to embed

        Returns:
            numpy array of embeddings
        """
        # Add 'query:' prefix for query texts in E5 model (recommended for semantic search)
        prefixed_text = f"query: {text}" if len(text.split()) > 1 else text
        return self.model.encode(prefixed_text, convert_to_numpy=True)

    def embed_texts(self, texts: List[str]) -> List[np.ndarray]:
        """
        Embed multiple texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of numpy arrays
        """
        # Add 'passage:' prefix for document texts in E5 model
        prefixed_texts = [f"passage: {text}" for text in texts]
        return self.model.encode(prefixed_texts, convert_to_numpy=True).tolist()

    def index_poems(
        self,
        poems_df: pd.DataFrame,
        batch_size: int = 100,
        clear_existing: bool = False,
        checkpoint_every: int = 10000
    ) -> int:
        """
        Index poems into ChromaDB collection with progress bars and checkpointing.

        Args:
            poems_df: DataFrame with poem data (requires columns: poem_id, first_hemistich, poet, etc.)
            batch_size: Number of poems to embed at once
            clear_existing: Whether to clear existing collection first
            checkpoint_every: Save progress every N poems

        Returns:
            Number of poems indexed
        """
        if clear_existing:
            logger.warning("Clearing existing collection...")
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )

        total_poems = len(poems_df)
        logger.info(f"Indexing {total_poems} poems into ChromaDB...")

        indexed_count = 0
        failed_batches = []

        # Use tqdm for progress tracking
        with tqdm(total=total_poems, desc="Indexing poems", unit="poem") as pbar:
            for batch_start in range(0, total_poems, batch_size):
                batch_end = min(batch_start + batch_size, total_poems)
                batch = poems_df.iloc[batch_start:batch_end]

                try:
                    # Prepare poem texts for embedding
                    poem_texts = batch['first_hemistich'].fillna('').astype(str).tolist()

                    # Get poem IDs and metadata
                    poem_ids = [f"poem_{i}" for i in batch.index]

                    metadatas = []
                    for idx, row in batch.iterrows():
                        metadata = {
                            'poem_id': str(row.get('poem_id', idx)),
                            'poet': str(row.get('poet', 'Unknown')),
                            'meter': str(row.get('meter', 'Unknown')),
                            'era': str(row.get('era', 'Unknown')),
                            'rhyme': str(row.get('rhyme', 'Unknown')),
                            'first_hemistich': str(row.get('first_hemistich', '')),
                            'second_hemistich': str(row.get('second_hemistich', ''))
                        }
                        metadatas.append(metadata)

                    # Embed the batch
                    embeddings = self.embed_texts(poem_texts)

                    # Add to ChromaDB
                    self.collection.add(
                        ids=poem_ids,
                        embeddings=embeddings,
                        metadatas=metadatas
                    )

                    indexed_count += len(batch)
                    pbar.update(len(batch))

                    # Checkpoint
                    if indexed_count % checkpoint_every == 0:
                        self.persist()
                        logger.info(f"Checkpoint: {indexed_count}/{total_poems} poems indexed")

                except Exception as e:
                    logger.error(f"Failed to index batch {batch_start}-{batch_end}: {e}")
                    failed_batches.append((batch_start, batch_end))
                    # Continue with next batch instead of failing entirely
                    pbar.update(len(batch))
                    continue

        # Final persist
        self.persist()
        
        if failed_batches:
            logger.warning(f"Failed to index {len(failed_batches)} batches: {failed_batches}")
        
        logger.info(f"Successfully indexed {indexed_count}/{total_poems} poems.")
        return indexed_count


    def semantic_search(
        self,
        query: str,
        top_k: int = 5,
        where_filter: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Perform semantic search on poems.

        Args:
            query: Search query in Arabic
            top_k: Number of results to return
            where_filter: Optional ChromaDB filter for metadata (e.g., {"poet": "name"})

        Returns:
            List of matching poems with scores
        """
        # Embed the query
        query_embedding = self.embed_text(query).tolist()

        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter
        )

        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids']) > 0:
            for idx, poem_id in enumerate(results['ids'][0]):
                poem_data = results['metadatas'][0][idx]
                distance = results['distances'][0][idx] if results['distances'] else None

                # Convert cosine distance to similarity score (0-1)
                similarity_score = 1 - distance if distance is not None else 0

                formatted_results.append({
                    'poem_id': poem_data.get('poem_id'),
                    'poet': poem_data.get('poet'),
                    'first_hemistich': poem_data.get('first_hemistich'),
                    'second_hemistich': poem_data.get('second_hemistich'),
                    'meter': poem_data.get('meter'),
                    'era': poem_data.get('era'),
                    'rhyme': poem_data.get('rhyme'),
                    'similarity_score': float(similarity_score)
                })

        return formatted_results

    def semantic_search_with_metadata_filter(
        self,
        query: str,
        top_k: int = 5,
        poet: Optional[str] = None,
        meter: Optional[str] = None,
        era: Optional[str] = None,
        rhyme: Optional[str] = None
    ) -> List[Dict]:
        """
        Perform semantic search with metadata filtering.

        Args:
            query: Search query
            top_k: Number of results
            poet: Filter by poet name
            meter: Filter by meter
            era: Filter by era
            rhyme: Filter by rhyme

        Returns:
            List of matching poems
        """
        # Build the filter
        filters = []
        if poet:
            filters.append({"poet": poet})
        if meter:
            filters.append({"meter": meter})
        if era:
            filters.append({"era": era})
        if rhyme:
            filters.append({"rhyme": rhyme})

        # Combine filters with OR logic
        where_filter = None
        if filters:
            if len(filters) == 1:
                where_filter = filters[0]
            else:
                where_filter = {"$or": filters}

        return self.semantic_search(query, top_k, where_filter)

    def get_collection_stats(self) -> Dict:
        """Get statistics about the indexed poems collection."""
        count = self.collection.count()
        return {
            'collection_name': self.collection_name,
            'total_poems': count,
            'model': self.model_name,
            'embedding_dimension': self.model.get_sentence_embedding_dimension()
        }

    def persist(self):
        """Persist the ChromaDB collection to disk."""
        self.client.persist()
        print(f"ChromaDB collection persisted to {self.db_path}")


# Helper function to create a sample embedding index from JSON annotations
def create_sample_index_from_annotations(
    annotations_path: str,
    db_path: str = "./chroma_db"
) -> SemanticSearchEngine:
    """
    Create a semantic search index from annotation JSON file.

    Args:
        annotations_path: Path to JSON file with poem annotations
        db_path: Path for ChromaDB storage

    Returns:
        Initialized SemanticSearchEngine instance
    """
    print(f"Loading annotations from {annotations_path}...")

    with open(annotations_path, 'r', encoding='utf-8') as f:
        annotations = json.load(f)

    # Convert annotations to DataFrame
    poems_data = []
    for poem in annotations:
        poems_data.append({
            'poem_id': poem.get('poem_id'),
            'poet': poem.get('poet', 'Unknown'),
            'first_hemistich': poem.get('sample_verses', [{}])[0].get('first_hemistich', ''),
            'second_hemistich': poem.get('sample_verses', [{}])[0].get('second_hemistich', ''),
            'meter': poem.get('meter', 'Unknown'),
            'era': poem.get('era', 'Unknown'),
            'rhyme': poem.get('rhyme', 'Unknown'),
            'bahr': poem.get('bahr', ''),
            'qafiyah': poem.get('qafiyah', '')
        })

    poems_df = pd.DataFrame(poems_data)

    # Initialize search engine and index
    engine = SemanticSearchEngine(db_path=db_path)
    engine.index_poems(poems_df, clear_existing=True)

    return engine
