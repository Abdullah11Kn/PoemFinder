#!/usr/bin/env python3
"""
CSV Indexer - Load and index the poems dataset for fast metadata lookup
"""

import pandas as pd
from typing import Dict, List, Set, Optional
from pathlib import Path


class PoemsIndexer:
    """Index and query the poems dataset efficiently."""

    def __init__(self, csv_path: str = "AraPoems_Dataset.csv"):
        """
        Initialize indexer by loading the CSV.

        Args:
            csv_path: Path to the AraPoems_Dataset.csv file
        """
        print("📚 Loading poems dataset...")
        self.df = pd.read_csv(csv_path, low_memory=False)
        print(f"✅ Loaded {len(self.df)} poems")

        # Build metadata indexes
        self._build_indexes()

    def _build_indexes(self):
        """Build lookup tables for metadata fields."""
        print("🔍 Building metadata indexes...")

        # Poet index (case-insensitive, fuzzy-match friendly)
        self.poets = set(self.df['poet'].dropna().unique())
        self.poets_lower = {p.lower(): p for p in self.poets}

        # Meter indexes (both English and Arabic)
        self.meters_en = set(self.df['meter'].dropna().unique())
        self.meters_ar = set(self.df['البحر'].dropna().unique())
        self.meters_all = self.meters_en | self.meters_ar

        # Sub-meter indexes
        self.submeters_en = set(self.df['sub_meter'].dropna().unique())
        self.submeters_ar = set(self.df['جزء البحر'].dropna().unique())
        self.submeters_all = self.submeters_en | self.submeters_ar

        # Era
        self.eras = set(self.df['era'].dropna().unique())
        self.eras_lower = {e.lower(): e for e in self.eras}

        # Rhyme indexes
        self.rhymes_en = set(self.df['rhyme'].dropna().unique())
        self.rhymes_ar = set(self.df['قافية'].dropna().unique())
        self.rhymes_all = self.rhymes_en | self.rhymes_ar

        # Type indexes
        self.types_en = set(self.df['type_en'].dropna().unique())
        self.types_ar = set(self.df['type_ar'].dropna().unique())
        self.types_all = self.types_en | self.types_ar

        # Gender
        self.genders = set(self.df['gender'].dropna().unique())

        print(f"✅ Indexed:")
        print(f"   - {len(self.poets)} poets")
        print(f"   - {len(self.meters_all)} meters (EN: {len(self.meters_en)}, AR: {len(self.meters_ar)})")
        print(f"   - {len(self.submeters_all)} sub-meters")
        print(f"   - {len(self.eras)} eras")
        print(f"   - {len(self.rhymes_all)} rhymes")
        print(f"   - {len(self.types_all)} types")
        print(f"   - {len(self.genders)} genders")

    def find_poet(self, poet_name: str) -> Optional[str]:
        """
        Find a poet by name (case-insensitive).

        Args:
            poet_name: Name of poet to search for

        Returns:
            Exact poet name if found, None otherwise
        """
        if not poet_name:
            return None

        # Exact match first
        if poet_name in self.poets:
            return poet_name

        # Case-insensitive match
        lower_name = poet_name.lower()
        if lower_name in self.poets_lower:
            return self.poets_lower[lower_name]

        # Partial match (contains)
        for poet in self.poets:
            if lower_name in poet.lower() or poet.lower() in lower_name:
                return poet

        return None

    def find_meter(self, meter_name: str) -> Optional[str]:
        """Find meter by name (handles both English and Arabic) - strict matching."""
        if not meter_name:
            return None

        meter_name = meter_name.strip()

        # Exact match
        if meter_name in self.meters_all:
            return meter_name

        # Case-insensitive for English only (not Arabic)
        meter_lower = meter_name.lower()
        for m in self.meters_en:
            if m.lower() == meter_lower:
                return m

        # For Arabic meters - stricter matching
        for m in self.meters_ar:
            if m == meter_name:
                return m

        # Don't do partial/fuzzy matching for meters - they need to be exact
        # because partial matches could return wrong meters
        return None

    def find_submeter(self, submeter_name: str) -> Optional[str]:
        """Find sub-meter by name."""
        if not submeter_name:
            return None

        if submeter_name in self.submeters_all:
            return submeter_name

        if submeter_name.lower() in [s.lower() for s in self.submeters_en]:
            for s in self.submeters_en:
                if s.lower() == submeter_name.lower():
                    return s

        return None

    def find_era(self, era_name: str) -> Optional[str]:
        """Find era by name."""
        if not era_name:
            return None

        if era_name in self.eras:
            return era_name

        lower_name = era_name.lower()
        if lower_name in self.eras_lower:
            return self.eras_lower[lower_name]

        return None

    def find_rhyme(self, rhyme_name: str) -> Optional[str]:
        """Find rhyme by name."""
        if not rhyme_name:
            return None

        if rhyme_name in self.rhymes_all:
            return rhyme_name

        if rhyme_name.lower() in [r.lower() for r in self.rhymes_en]:
            for r in self.rhymes_en:
                if r.lower() == rhyme_name.lower():
                    return r

        return None

    def find_type(self, type_name: str) -> Optional[str]:
        """Find type by name (English or Arabic)."""
        if not type_name:
            return None

        if type_name in self.types_all:
            return type_name

        # Try to find in either English or Arabic types
        for t in self.types_all:
            if type_name.lower() in t.lower() or t.lower() in type_name.lower():
                return t

        return None

    def find_gender(self, gender_char: str) -> Optional[str]:
        """Find gender (m or f)."""
        if not gender_char:
            return None

        if gender_char.lower() in ['m', 'f']:
            return gender_char.lower()
        if gender_char.lower() in ['ذكر', 'ذ']:
            return 'm'
        if gender_char.lower() in ['أنثى', 'ا']:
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

        Args:
            poet: Poet name
            meter: Meter name (English or Arabic)
            submeter: Sub-meter name
            era: Era name
            rhyme: Rhyme/قافية
            poem_type: Poem type
            gender: Gender of poet (m/f)

        Returns:
            Filtered DataFrame
        """
        result = self.df.copy()

        # Apply filters one by one
        if poet:
            result = result[result['poet'] == poet]

        if meter:
            # Check both English and Arabic meter columns
            result = result[
                (result['meter'] == meter) | (result['البحر'] == meter)
            ]

        if submeter:
            result = result[
                (result['sub_meter'] == submeter) | (result['جزء البحر'] == submeter)
            ]

        if era:
            result = result[result['era'] == era]

        if rhyme:
            result = result[
                (result['rhyme'] == rhyme) | (result['قافية'] == rhyme)
            ]

        if poem_type:
            result = result[
                (result['type_en'] == poem_type) | (result['type_ar'] == poem_type)
            ]

        if gender:
            result = result[result['gender'] == gender]

        return result

    def get_metadata_prompt(self) -> str:
        """
        Get a prompt listing all valid metadata values for the LLM.
        Useful for constraining model output.
        """
        prompt = f"""
المشاعر الصحيحة للشعراء المشهورين في قاعدة البيانات:

الشعراء (اختر منهم إن ذُكروا): {', '.join(list(self.poets)[:10])}... [وغيرهم]

الأوزان (البحور): {', '.join(sorted(self.meters_ar))}

العصور: {', '.join(sorted(self.eras))}

أنواع القصائد: {', '.join(sorted(self.types_ar)[:10])}

نوع الشاعر: ذكر أو أنثى
"""
        return prompt
