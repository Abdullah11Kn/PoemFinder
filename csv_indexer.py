#!/usr/bin/env python3
"""
CSV Indexer - Load and index the poems dataset for fast metadata lookup
Refactored to use DataManager (Polars) for memory efficiency.
"""

import pandas as pd
import polars as pl
from typing import Dict, List, Set, Optional
from arabic_utils import normalize_arabic
from data_manager import data_manager
import config
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Column name shortcuts from config
COLS = config.COLUMN_NAMES

class PoemsIndexer:
    """Index and query the poems dataset efficiently."""

    def __init__(self, csv_path: str = None):
        """
        Initialize indexer.
        Args:
            csv_path: Ignored, kept for backward compatibility. Uses DataManager.
        """
        logger.info("Accessing poems dataset via DataManager...")
        # We access the Polars DataFrame directly
        self.df = data_manager.df
        
        # Build metadata indexes
        self._build_indexes()

    def _build_indexes(self):
        """Build lookup tables for metadata fields using Polars."""
        logger.info("Building metadata indexes...")

        # Helper to get unique values efficiently
        def get_unique(col_name):
            if col_name in self.df.columns:
                return set(self.df[col_name].unique().drop_nulls().to_list())
            return set()

        # Poet index
        self.poets = get_unique('poet')
        self.poets_lower = {str(p).lower(): p for p in self.poets}
        # Normalized index for Arabic search
        self.poets_norm = {normalize_arabic(p): p for p in self.poets}

        # Meter indexes
        self.meters_en = get_unique('meter')
        self.meters_ar = get_unique('البحر')
        self.meters_all = self.meters_en | self.meters_ar
        self.meters_norm = {normalize_arabic(m): m for m in self.meters_all}

        # Sub-meter indexes
        self.submeters_en = get_unique('sub_meter')
        self.submeters_ar = get_unique('جزء البحر')
        self.submeters_all = self.submeters_en | self.submeters_ar
        self.submeters_norm = {normalize_arabic(s): s for s in self.submeters_all}

        # Era
        self.eras = get_unique('era')
        self.eras_lower = {str(e).lower(): e for e in self.eras}
        self.eras_norm = {normalize_arabic(e): e for e in self.eras}

        # Rhyme indexes
        self.rhymes_en = get_unique('rhyme')
        self.rhymes_ar = get_unique('قافية')
        self.rhymes_all = self.rhymes_en | self.rhymes_ar
        self.rhymes_norm = {normalize_arabic(r): r for r in self.rhymes_all}

        # Type indexes
        self.types_en = get_unique('type_en')
        self.types_ar = get_unique('type_ar')
        self.types_all = self.types_en | self.types_ar
        self.types_norm = {normalize_arabic(t): t for t in self.types_all}

        # Gender
        self.genders = get_unique('gender')


        logger.info(f"Indexed: {len(self.poets)} poets, {len(self.meters_all)} meters, {len(self.eras)} eras")

    def _generic_find(
        self, 
        value: str, 
        value_set: Set,
        case_map: Optional[Dict[str, str]] = None,
        norm_map: Optional[Dict[str, str]] = None,
        partial_match: bool = True
    ) -> Optional[str]:
        """
        Unified find logic with 4-level fallback.
        
        Args:
            value: Value to search for
            value_set: Set of valid values  
            case_map: Optional lowercase → original mapping
            norm_map: Optional normalized → original mapping (for Arabic)
            partial_match: Whether to perform partial matching
        """
        if not value:
            return None
            
        value = str(value).strip()
        
        # Level 1: Exact match
        if value in value_set:
            return value
        
        # Level 2: Case-insensitive match (English)
        if case_map:
            value_lower = value.lower()
            if value_lower in case_map:
                return case_map[value_lower]
                
        # Level 3: Normalized match (Arabic)
        if norm_map:
            value_norm = normalize_arabic(value)
            if value_norm in norm_map:
                return norm_map[value_norm]
        
        # Level 4: Partial match (contains)
        if partial_match:
            value_lower = value.lower()
            # Also try normalized partial match if Arabic
            value_norm = normalize_arabic(value) if norm_map else value_lower
            
            for item in value_set:
                item_str = str(item).lower()
                if value_lower in item_str or item_str in value_lower:
                    return item
                
                # Check normalized partial
                if norm_map:
                    item_norm = normalize_arabic(str(item))
                    if value_norm in item_norm or item_norm in value_norm:
                        return item
        
        return None

    def find_poet(self, poet_name: str) -> Optional[str]:
        """Find a poet by name with 4-level fallback."""
        return self._generic_find(
            poet_name,
            self.poets,
            self.poets_lower,
            self.poets_norm,
            partial_match=True
        )

    def find_meter(self, meter_name: str) -> Optional[str]:
        """Find meter by name with case-insensitive matching."""
        # Build case map on-demand
        meters_lower = {str(m).lower(): m for m in self.meters_all}
        return self._generic_find(
            meter_name,
            self.meters_all,
            meters_lower,
            self.meters_norm,
            partial_match=False  # Strict matching for meters
        )

    def find_submeter(self, submeter_name: str) -> Optional[str]:
        """Find submeter by name."""
        submeters_lower = {str(s).lower(): s for s in self.submeters_all}
        return self._generic_find(
            submeter_name,
            self.submeters_all,
            submeters_lower,
            self.submeters_norm,
            partial_match=False
        )

    def find_era(self, era_name: str) -> Optional[str]:
        """Find era by name with case-insensitive matching."""
        return self._generic_find(
            era_name,
            self.eras,
            self.eras_lower,
            self.eras_norm,
            partial_match=False
        )

    def find_rhyme(self, rhyme_name: str) -> Optional[str]:
        """Find rhyme by name."""
        rhymes_lower = {str(r).lower(): r for r in self.rhymes_all}
        return self._generic_find(
            rhyme_name,
            self.rhymes_all,
            rhymes_lower,
            self.rhymes_norm,
            partial_match=False
        )

    def find_type(self, type_name: str) -> Optional[str]:
        """Find poem type by name with partial matching."""
        types_lower = {str(t).lower(): t for t in self.types_all}
        return self._generic_find(
            type_name,
            self.types_all,
            types_lower,
            self.types_norm,
            partial_match=True  # Allow partial for types
        )

    def find_gender(self, gender_char: str) -> Optional[str]:
        """Find gender with Arabic/English support."""
        if not gender_char:
            return None
            
        g = str(gender_char).lower().strip()
        
        # Direct matches
        if g in ['m', 'f']:
            return g
            
        # Arabic mappings
        if g in ['ذكر', 'ذ']:
            return 'm'
        if g in ['أنثى', 'ا', 'انثى']:
            return 'f'
            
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
