#!/usr/bin/env python3
"""
Initialize ChromaDB vector database from AraPoems dataset.
This script indexes all poems for semantic search.

Usage:
    python initialize_embeddings.py [--csv-path PATH] [--db-path PATH] [--sample N]
"""

import sys
import argparse
import pandas as pd
from embeddings import SemanticSearchEngine


def initialize_from_csv(
    csv_path: str = "AraPoems_Dataset.csv",
    db_path: str = "./chroma_db",
    sample_size: int = None,
    batch_size: int = 100
):
    """
    Initialize ChromaDB from CSV dataset.

    Args:
        csv_path: Path to the AraPoems_Dataset.csv file
        db_path: Path for ChromaDB storage
        sample_size: Optional limit for number of poems to index (for testing)
        batch_size: Number of poems to process in each batch
    """
    try:
        print(f"Reading CSV from {csv_path}...")
        # Read only necessary columns to save memory
        columns_to_read = [
            'poem_id', 'first_hemistich', 'second_hemistich', 'poet',
            'meter', 'era', 'rhyme', 'البحر', 'جزء البحر', 'type_en'
        ]

        # Try to read with selected columns, fallback to reading all
        try:
            poems_df = pd.read_csv(csv_path, usecols=columns_to_read)
        except ValueError:
            print("Reading all columns (some expected columns not found)...")
            poems_df = pd.read_csv(csv_path)

        total_rows = len(poems_df)
        print(f"Loaded {total_rows} poems from CSV.")

        # Apply sample limit if specified
        if sample_size and sample_size < total_rows:
            poems_df = poems_df.head(sample_size)
            print(f"Using sample of {sample_size} poems for testing.")

        # Initialize search engine
        print(f"Initializing ChromaDB at {db_path}...")
        engine = SemanticSearchEngine(db_path=db_path)

        # Index poems
        print("\nStarting indexing process...")
        indexed_count = engine.index_poems(
            poems_df,
            batch_size=batch_size,
            clear_existing=True
        )

        # Persist to disk
        engine.persist()

        # Print statistics
        stats = engine.get_collection_stats()
        print("\n" + "=" * 50)
        print("Indexing Complete!")
        print("=" * 50)
        print(f"Collection: {stats['collection_name']}")
        print(f"Total poems indexed: {stats['total_poems']}")
        print(f"Model: {stats['model']}")
        print(f"Embedding dimension: {stats['embedding_dimension']}")
        print(f"Storage location: {db_path}")
        print("=" * 50)

        return engine

    except FileNotFoundError:
        print(f"Error: File not found - {csv_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error during initialization: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Initialize ChromaDB vector database for semantic poetry search"
    )
    parser.add_argument(
        "--csv-path",
        default="AraPoems_Dataset.csv",
        help="Path to AraPoems_Dataset.csv file"
    )
    parser.add_argument(
        "--db-path",
        default="./chroma_db",
        help="Path for ChromaDB storage"
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=None,
        help="Optional: index only first N poems (useful for testing)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Batch size for embedding processing"
    )

    args = parser.parse_args()

    initialize_from_csv(
        csv_path=args.csv_path,
        db_path=args.db_path,
        sample_size=args.sample,
        batch_size=args.batch_size
    )


if __name__ == "__main__":
    main()
