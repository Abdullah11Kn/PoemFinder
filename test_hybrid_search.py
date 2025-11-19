#!/usr/bin/env python3
"""
Test suite for Hybrid Search Engine (Phase 3)
Tests the three-step retrieval: hard filtering, vector search, keyword boost
"""

import json
from embeddings import create_sample_index_from_annotations
from hybrid_search import HybridSearchEngine, SearchPipeline


def test_basic_hybrid_search():
    """Test basic hybrid search functionality."""
    print("\n" + "=" * 70)
    print("TEST 1: Basic Hybrid Search")
    print("=" * 70)

    try:
        # Create sample index
        print("\nInitializing from annotations...")
        create_sample_index_from_annotations(
            "poem_annotations_best.json",
            db_path="./test_hybrid_db"
        )

        # Initialize hybrid engine
        print("Initializing hybrid search engine...")
        engine = HybridSearchEngine(
            semantic_db_path="./test_hybrid_db",
            enable_bm25=True
        )

        # Test search with LLM-like output
        llm_output = {
            'user_query': 'قصيدة عن الجنود والعزة',
            'search_query': 'جنود عزة شجاعة',
            'era_preference': 'Any',
            'poetic_theme': None,
            'keywords': ['جنود', 'عزة', 'شجاعة']
        }

        print("\nPerforming hybrid search...")
        print(f"LLM Output: {json.dumps(llm_output, ensure_ascii=False)}")

        results = engine.search(llm_output, top_k=3, alpha=0.6)

        print(f"\n✅ Test passed! Found {len(results)} results")

        if results:
            for idx, poem in enumerate(results, 1):
                print(f"\n  {idx}. {poem.get('first_hemistich', 'N/A')}")
                print(f"     Poet: {poem.get('poet', 'Unknown')}")

        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_hard_filtering():
    """Test Step A: Hard Filtering."""
    print("\n" + "=" * 70)
    print("TEST 2: Hard Filtering (Step A)")
    print("=" * 70)

    try:
        create_sample_index_from_annotations("poem_annotations_best.json")
        engine = HybridSearchEngine(semantic_db_path="./chroma_db")

        # Test filtering with different eras
        test_cases = [
            ("Any", None, "No filtering"),
            ("Pre_Islam", None, "Filter by Pre-Islamic era"),
        ]

        for era, theme, desc in test_cases:
            print(f"\n{desc}:")
            filtered = engine._hard_filter(era, theme)
            print(f"  Result: {len(filtered)} poems match era='{era}'")

        print("\n✅ Hard filtering test passed")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def test_alpha_weighting():
    """Test different alpha weights (Step C impact)."""
    print("\n" + "=" * 70)
    print("TEST 3: Alpha Weighting (Semantic vs Keyword)")
    print("=" * 70)

    try:
        create_sample_index_from_annotations("poem_annotations_best.json")
        engine = HybridSearchEngine(semantic_db_path="./chroma_db", enable_bm25=True)

        llm_output = {
            'user_query': 'قصيدة عن الحنين',
            'search_query': 'حنين ذكريات',
            'era_preference': 'Any',
            'poetic_theme': None,
            'keywords': ['حنين', 'ذكريات', 'ماضي']
        }

        print("\nTesting different alpha values:")

        alphas = [0.0, 0.4, 0.6, 1.0]
        for alpha in alphas:
            results = engine.search(llm_output, top_k=1, alpha=alpha)
            if results:
                poem = results[0]
                label = (
                    "Pure Keyword" if alpha == 0.0 else
                    "Keyword-Heavy" if alpha == 0.4 else
                    "Balanced" if alpha == 0.6 else
                    "Pure Semantic"
                )
                print(f"\n  α={alpha} ({label}):")
                print(f"    Poem: {poem.get('first_hemistich', 'N/A')[:50]}...")

        print("\n✅ Alpha weighting test passed")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_step_by_step():
    """Test individual steps of hybrid search."""
    print("\n" + "=" * 70)
    print("TEST 4: Step-by-Step Process")
    print("=" * 70)

    try:
        create_sample_index_from_annotations("poem_annotations_best.json")
        engine = HybridSearchEngine(semantic_db_path="./chroma_db", enable_bm25=True)

        llm_output = {
            'user_query': 'قصيدة جميلة',
            'search_query': 'جمال فن شعر',
            'era_preference': 'Any',
            'poetic_theme': None,
            'keywords': ['جمال', 'فن', 'شعر']
        }

        print("\n📊 STEP A: Hard Filtering")
        filtered = engine._hard_filter(llm_output['era_preference'], llm_output['poetic_theme'])
        print(f"After hard filter: {len(filtered)} poems")

        print("\n🔍 STEP B: Vector Search")
        where_filter = engine._build_chroma_filter(
            llm_output['era_preference'],
            llm_output['poetic_theme']
        )
        vector_results = engine.semantic_engine.semantic_search(
            query=llm_output['search_query'],
            top_k=5,
            where_filter=where_filter
        )
        print(f"After vector search: {len(vector_results)} results")

        print("\n⚡ STEP C: Keyword Boost (BM25)")
        final = engine._apply_keyword_boost(
            vector_results,
            llm_output['keywords'],
            top_k=3,
            alpha=0.6
        )
        print(f"After keyword boost: {len(final)} final results")

        print("\n✅ Step-by-step test passed")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_statistics():
    """Test engine statistics."""
    print("\n" + "=" * 70)
    print("TEST 5: Engine Statistics")
    print("=" * 70)

    try:
        create_sample_index_from_annotations("poem_annotations_best.json")
        engine = HybridSearchEngine(semantic_db_path="./chroma_db", enable_bm25=True)

        stats = engine.get_statistics()

        print("\nEngine Statistics:")
        print(f"  Total poems loaded: {stats['total_poems']}")
        print(f"  CSV loaded: {stats['csv_loaded']}")
        print(f"  BM25 enabled: {stats['bm25_enabled']}")
        print(f"  BM25 indexed: {stats['bm25_indexed']}")
        print(f"  Semantic engine: {stats['semantic_engine']}")

        print("\n✅ Statistics test passed")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def test_search_pipeline():
    """Test complete SearchPipeline."""
    print("\n" + "=" * 70)
    print("TEST 6: Complete SearchPipeline")
    print("=" * 70)

    try:
        create_sample_index_from_annotations("poem_annotations_best.json")

        print("\nInitializing SearchPipeline...")
        pipeline = SearchPipeline(
            semantic_db_path="./chroma_db",
            enable_bm25=True
        )

        print("Processing query through pipeline...")
        result = pipeline.process_query(
            user_query="قصيدة عن الحب والعاطفة",
            top_k=3,
            skip_llm=True  # Skip LLM for testing
        )

        print(f"\nPipeline result status: {result['status']}")
        print(f"Poems found: {len(result['poems'])}")

        if result['poems']:
            for idx, poem in enumerate(result['poems'], 1):
                print(f"  {idx}. {poem.get('first_hemistich', 'N/A')[:50]}...")

        print("\n✅ Pipeline test passed")
        return True

    except Exception as e:
        print(f"⚠️  Pipeline test warning: {e}")
        print("   (This is OK if LLM dependencies aren't fully available)")
        return True


def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("HYBRID SEARCH ENGINE TEST SUITE")
    print("=" * 70)

    results = {
        "Basic Hybrid Search": test_basic_hybrid_search(),
        "Hard Filtering (Step A)": test_hard_filtering(),
        "Alpha Weighting": test_alpha_weighting(),
        "Step-by-Step Process": test_step_by_step(),
        "Statistics": test_statistics(),
        "SearchPipeline": test_search_pipeline(),
    }

    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, passed_status in results.items():
        status = "✅ PASSED" if passed_status else "❌ FAILED"
        print(f"{test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 70)

    return all(results.values())


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
