#!/usr/bin/env python3
"""
Test script for QueryParser.
Verifies LLM extraction, rule-based fallback, and hybrid merge logic.
"""

import time
import json
import logging
from query_parser import QueryParser

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

from csv_indexer import PoemsIndexer

def test_query_parser():
    print("🧠 Initializing QueryParser...")
    try:
        # Initialize indexer first
        indexer = PoemsIndexer()
        parser = QueryParser(indexer)
    except Exception as e:
        print(f"❌ Failed to initialize QueryParser: {e}")
        return

    test_cases = [
        # 1. Simple Poet
        "poems by Antarah",
        
        # 2. Era & Theme
        "Abbasid poems about love",
        
        # 3. Meter Specific
        "poems in Tawil meter",
        
        # 4. Rhyme Specific
        "poems ending with Qaf",
        
        # 5. Complex Combination
        "Sad poems by Mutanabbi about pride in Basit meter",
        
        # 6. Arabic Query
        "قصائد غزل للمتنبي",
        
        # 7. Edge Case: Unknown Poet
        "poems by Batman",
        
        # 8. Edge Case: Gibberish
        "xyz123 testing"
    ]

    results = []

    print(f"\n🧪 Running {len(test_cases)} test cases...\n")

    for query in test_cases:
        print(f"🔍 Testing: '{query}'")
        start_time = time.time()
        
        try:
            metadata = parser.parse_metadata(query)
            duration = time.time() - start_time
            
            # Extract key fields for display
            poet = metadata.get('poet')
            era = metadata.get('era')
            meter = metadata.get('meter')
            theme = metadata.get('type')
            rhyme = metadata.get('rhyme')
            # Confidence not yet implemented in output
            confidence = "N/A"
            
            results.append([
                query,
                poet or "-",
                era or "-",
                meter or "-",
                theme or "-",
                rhyme or "-",
                confidence,
                f"{duration:.2f}s"
            ])
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"❌ Error parsing '{query}': {e}")
            results.append([query, "ERROR", "-", "-", "-", "-", "0.00", "-"])

    # Display results table
    print("\n📊 Test Results:\n")
    print(f"{'Query':<50} | {'Poet':<20} | {'Era':<15} | {'Meter':<15} | {'Theme':<15} | {'Rhyme':<10} | {'Conf':<6} | {'Time':<6}")
    print("-" * 160)
    
    for row in results:
        query, poet, era, meter, theme, rhyme, conf, duration = row
        print(f"{query:<50} | {poet:<20} | {era:<15} | {meter:<15} | {theme:<15} | {rhyme:<10} | {conf:<6} | {duration:<6}")

if __name__ == "__main__":
    test_query_parser()
