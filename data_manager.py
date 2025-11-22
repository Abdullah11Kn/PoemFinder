"""
Data Manager Module
Handles efficient data loading and access using Polars.
Implements Singleton pattern to prevent double-loading of the dataset.
"""

import polars as pl
import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict, Any
import config

class DataManager:
    _instance = None
    _df: Optional[pl.DataFrame] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DataManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        # Initialize only once
        if self._df is None:
            self.load_data()

    def load_data(self):
        """Load the dataset using Polars for performance."""
        print(f"📚 Loading dataset from {config.DATASET_PATH}...")
        try:
            # Polars is much faster and memory efficient
            self._df = pl.read_csv(
                config.DATASET_PATH,
                ignore_errors=True,  # Handle malformed lines gracefully
                infer_schema_length=10000
            ).with_row_index("poem_id")
            print(f"✅ Loaded {len(self._df)} poems efficiently.")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            # Fallback to empty dataframe if file missing
            self._df = pl.DataFrame()

    @property
    def df(self) -> pl.DataFrame:
        """Access the Polars DataFrame."""
        if self._df is None:
            self.load_data()
        return self._df

    def get_pandas_df(self) -> pd.DataFrame:
        """
        Get a Pandas DataFrame copy (only if absolutely necessary).
        WARNING: This consumes extra memory.
        """
        return self.df.to_pandas()

    def filter_poems(self, filters: Dict[str, Any]) -> pl.DataFrame:
        """
        Efficiently filter poems using Polars expressions.
        
        Args:
            filters: Dictionary of column_name -> value
            
        Returns:
            Filtered Polars DataFrame
        """
        if self._df is None:
            return pl.DataFrame()
            
        query = self._df.lazy()
        
        for col, val in filters.items():
            if val and col in self._df.columns:
                # Case-insensitive string matching for string columns
                if self._df[col].dtype == pl.Utf8:
                    # Note: Polars doesn't have a direct case-insensitive equals for all versions,
                    # so we normalize to lowercase for comparison if needed, 
                    # but for exact matches we just use eq.
                    # For now, let's assume exact match for metadata like 'era', 'meter'
                    query = query.filter(pl.col(col) == val)
                else:
                    query = query.filter(pl.col(col) == val)
                    
        return query.collect()

    def get_unique_values(self, column: str) -> List[str]:
        """Get unique values for a column efficiently."""
        if column not in self.df.columns:
            return []
        return self.df[column].unique().drop_nulls().to_list()

# Global instance
data_manager = DataManager()
