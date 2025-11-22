#!/usr/bin/env python3
"""
Test script for Arabic Search Optimization.
Verifies that normalization allows finding terms despite spelling variations.
"""

import sys
import time
import json
import logging
from csv_indexer import PoemsIndexer
from query_parser import QueryParser
from arabic_utils import normalize_arabic

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_arabic_search():
    print("🧠 Initializing System...")
    try:
        indexer = PoemsIndexer()
        parser = QueryParser(indexer)
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return

    # Test Cases: (Query, Expected Field, Expected Value Substring)
    test_cases = [
        # 1. Alef Normalization: "احمد" vs "أحمد"
        ("قصائد احمد شوقي", "poet", "أحمد شوقي"),
        
        # 2. Taa Marbuta: "عنتره" (Haa) vs "عنترة" (Taa Marbuta)
        ("قصائد عنتره", "poet", "عنترة"),
        
        # 3. Diacritics Removal: "أَحْمَدُ شَوْقِي" vs "أحمد شوقي"
        ("قصائد أَحْمَدُ شَوْقِي", "poet", "أحمد شوقي"),
        
        # 4. Hamza Variations: "امرؤ القيس"
        ("قصائد امرؤ القيس", "poet", "امرؤ القيس"),
        
        # 5. Era Mapping: "الأندلس" -> "Andalusian"
        ("شعر من العصر الاندلسي", "era", "Andalusian"),
        
        # 6. Meter Mapping: "الطويل" -> "taweel"
        ("قصائد على البحر الطويل", "meter", "taweel"),
    ]

    print(f"\n🧪 Running {len(test_cases)} Arabic normalization tests...\n")
    
    passed = 0
    
    for query, field, expected in test_cases:
        print(f"🔍 Query: '{query}'")
        start_time = time.time()
        
        try:
            metadata = parser.parse_metadata(query)
            duration = time.time() - start_time
            
            actual = metadata.get(field)
            
            # Check if expected substring is in actual value
            is_match = False
            if actual:
                # Normalize both for comparison to be fair, though we expect exact index return
                if expected in actual:
                    is_match = True
            
            status = "✅ PASS" if is_match else "❌ FAIL"
            if is_match:
                passed += 1
            
            print(f"   Result: {field}={actual} | Expected: {expected}")
            print(f"   {status} ({duration:.2f}s)\n")
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}\n")

    print(f"📊 Summary: {passed}/{len(test_cases)} passed.")

if __name__ == "__main__":
    test_arabic_search()
