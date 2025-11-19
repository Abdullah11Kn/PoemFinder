#!/usr/bin/env python3
"""
CSV Indexer - Load and index the poems dataset for fast metadata lookup
Refactored to use DataManager (Polars) for memory efficiency.
"""

import pandas as pd
import polars as pl
from typing import Dict, List, Set, Optional
from data_manager import data_manager

class PoemsIndexer:
    """Index and query the poems dataset efficiently."""

    def __init__(self, csv_path: str = None):
        """
        Initialize indexer.
        Args:
            csv_path: Ignored, kept for backward compatibility. Uses DataManager.
        """
        print("📚 Accessing poems dataset via DataManager...")
        # We access the Polars DataFrame directly
        self.df = data_manager.df
        
        # Build metadata indexes
        self._build_indexes()

    def _build_indexes(self):
        """Build lookup tables for metadata fields using Polars."""
        print("🔍 Building metadata indexes...")

        # Helper to get unique values efficiently
        def get_unique(col_name):
            if col_name in self.df.columns:
                return set(self.df[col_name].unique().drop_nulls().to_list())
            return set()

        # Poet index
        self.poets = get_unique('poet')
        self.poets_lower = {str(p).lower(): p for p in self.poets}

        # Meter indexes
        self.meters_en = get_unique('meter')
        self.meters_ar = get_unique('البحر')
        self.meters_all = self.meters_en | self.meters_ar

        # Sub-meter indexes
        self.submeters_en = get_unique('sub_meter')
        self.submeters_ar = get_unique('جزء البحر')
        self.submeters_all = self.submeters_en | self.submeters_ar

        # Era
        self.eras = get_unique('era')
        self.eras_lower = {str(e).lower(): e for e in self.eras}

        # Rhyme indexes
        self.rhymes_en = get_unique('rhyme')
        self.rhymes_ar = get_unique('قافية')
        self.rhymes_all = self.rhymes_en | self.rhymes_ar

        # Type indexes
        self.types_en = get_unique('type_en')
        self.types_ar = get_unique('type_ar')
        self.types_all = self.types_en | self.types_ar

        # Gender
        self.genders = get_unique('gender')

        print(f"✅ Indexed:")
        print(f"   - {len(self.poets)} poets")
        print(f"   - {len(self.meters_all)} meters")
        print(f"   - {len(self.eras)} eras")

    def find_poet(self, poet_name: str) -> Optional[str]:
        """Find a poet by name (case-insensitive)."""
        if not poet_name:
            return None

        # Exact match first
        if poet_name in self.poets:
            return poet_name

        # Case-insensitive match
        lower_name = poet_name.lower()
        if lower_name in self.poets_lower:
            return self.poets_lower[lower_name]

        # Partial match (contains) - slower but useful
        # Note: iterating over set is fast enough for 3000 poets
        for poet in self.poets:
            if lower_name in str(poet).lower() or str(poet).lower() in lower_name:
                return poet

        return None

    def find_meter(self, meter_name: str) -> Optional[str]:
        """Find meter by name."""
        if not meter_name:
            return None
        
        meter_name = meter_name.strip()
        if meter_name in self.meters_all:
            return meter_name
            
        # Case insensitive check
        meter_lower = meter_name.lower()
        for m in self.meters_all:
            if str(m).lower() == meter_lower:
                return m
        return None

    def find_submeter(self, submeter_name: str) -> Optional[str]:
        if not submeter_name: return None
        if submeter_name in self.submeters_all: return submeter_name
        return None

    def find_era(self, era_name: str) -> Optional[str]:
        if not era_name: return None
        if era_name in self.eras: return era_name
        if era_name.lower() in self.eras_lower: return self.eras_lower[era_name.lower()]
        return None

    def find_rhyme(self, rhyme_name: str) -> Optional[str]:
        if not rhyme_name: return None
        if rhyme_name in self.rhymes_all: return rhyme_name
        return None

    def find_type(self, type_name: str) -> Optional[str]:
        if not type_name: return None
        if type_name in self.types_all: return type_name
        for t in self.types_all:
            if type_name.lower() in str(t).lower():
                return t
        return None

    def find_gender(self, gender_char: str) -> Optional[str]:
        if not gender_char: return None
        g = gender_char.lower()
        if g in ['m', 'f']: return g
        if g in ['ذكر', 'ذ']: return 'm'
        if g in ['أنثى', 'ا']: return 'f'
        return None

    def filter_poems(
        self,
        poet: Optional[str] = None,
        meter: Optional[str] = None,
        submeter: Optional[str] = None,
        era: Optional[str] = None,
        rhyme: Optional[str] = None,
        poem_type: Optional[str] = None,
        gender: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Filter poems by metadata.
        Returns a Pandas DataFrame for compatibility with existing code.
        """
        # Start with lazy query
        q = self.df.lazy()

        if poet:
            q = q.filter(pl.col('poet') == poet)

        if meter:
            # Check both English and Arabic meter columns
            q = q.filter((pl.col('meter') == meter) | (pl.col('البحر') == meter))

        if submeter:
            q = q.filter((pl.col('sub_meter') == submeter) | (pl.col('جزء البحر') == submeter))

        if era:
            q = q.filter(pl.col('era') == era)

        if rhyme:
            q = q.filter((pl.col('rhyme') == rhyme) | (pl.col('قافية') == rhyme))

        if poem_type:
            q = q.filter((pl.col('type_en') == poem_type) | (pl.col('type_ar') == poem_type))

        if gender:
            q = q.filter(pl.col('gender') == gender)

        # Collect and convert to Pandas
        # This is where we pay the memory cost, but only for the filtered result
        return q.collect().to_pandas()

    def get_metadata_prompt(self) -> str:
        """Get a prompt listing all valid metadata values."""
        # Convert sets to sorted lists for display
        poets_list = sorted([str(p) for p in self.poets])[:10]
        meters_list = sorted([str(m) for m in self.meters_ar])
        eras_list = sorted([str(e) for e in self.eras])
        types_list = sorted([str(t) for t in self.types_ar])[:10]

        prompt = f"""
المشاعر الصحيحة للشعراء المشهورين في قاعدة البيانات:

الشعراء (اختر منهم إن ذُكروا): {', '.join(poets_list)}... [وغيرهم]

الأوزان (البحور): {', '.join(meters_list)}

العصور: {', '.join(eras_list)}

أنواع القصائد: {', '.join(types_list)}

نوع الشاعر: ذكر أو أنثى
"""
        return prompt
