#!/usr/bin/env python3
"""
Quick test of the PoemFinder pipeline
This shows how to use the system programmatically
"""

from main import PoemFinder
import json

def test_pipeline():
    """Test the pipeline with a sample Arabic query."""

    print("=" * 70)
    print("🧪 Testing PoemFinder Pipeline")
    print("=" * 70)

    # Initialize the system
    print("\n📥 Initializing PoemFinder...")
    finder = PoemFinder()

    # Test query (a sample Arabic emotional query)
    test_query = "أشعر بالحنين إلى أيام الماضي الجميلة وأريد شعراً يعبر عن هذا الشعور"

    print(f"\n📝 Test Query: {test_query}")
    print("\n" + "=" * 70)
    print("⏳ Waiting for Ollama/ALLaM response...")
    print("=" * 70)

    # Process the query
    result = finder.process_query(test_query, top_k=3)

    # Display results
    if "error" in result:
        print(f"\n❌ Error: {result['error']}")
        print("\n💡 Make sure Ollama is running:")
        print("   1. Open terminal")
        print("   2. Run: ollama serve")
        print("   3. In another terminal, run this test again")
    else:
        print("\n✅ Pipeline executed successfully!")
        print("\n" + "=" * 70)
        print("📊 ANALYSIS DETAILS")
        print("=" * 70)

        analysis = result['analysis']
        print(f"\n✓ Query Summary: {analysis['query_summary']}")
        print(f"✓ Emotions: {', '.join(analysis['emotions'][:3])}")
        print(f"✓ Tone: {analysis['tone']}")
        print(f"✓ Themes: {', '.join(analysis['themes'][:3])}")
        print(f"✓ Keywords: {', '.join(analysis['keywords'][:5])}")
        print(f"✓ Confidence: {analysis['confidence']}/5")

        if result['poem_count'] > 0:
            print(f"\n✓ Found {result['poem_count']} matching poems")
        else:
            print("\n⚠️  No poems matched the criteria (dataset may need more structured retrieval)")


if __name__ == "__main__":
    test_pipeline()
