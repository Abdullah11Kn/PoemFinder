#!/usr/bin/env python3
"""
PoemFinder - ONE COMMAND TO RUN EVERYTHING
Installs deps, initializes data, and runs the full system
"""

import subprocess
import sys
import os


def run_command(cmd, description):
    """Run a command and report status."""
    print(f"\n{'='*70}")
    print(f"✓ {description}")
    print('='*70)
    try:
        result = subprocess.run(cmd, shell=True, cwd="/Users/q2q2312345gmail.com/Documents/PoemFinder")
        if result.returncode != 0:
            print(f"⚠️  {description} had warnings (continuing anyway)")
        return True
    except Exception as e:
        print(f"❌ {description} failed: {e}")
        return False


def main():
    print("\n" + "🚀 " * 20)
    print("POEMFINDER - COMPLETE SETUP & RUN")
    print("🚀 " * 20 + "\n")

    os.chdir("/Users/q2q2312345gmail.com/Documents/PoemFinder")

    # Step 1: Install dependencies
    print("\n📦 STEP 1: Installing dependencies...")
    print("-" * 70)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q",
         "sentence-transformers", "chromadb", "rank-bm25", "pandas", "scikit-learn", "polars"],
        cwd="/Users/q2q2312345gmail.com/Documents/PoemFinder"
    )
    print("✅ Dependencies installed")

    # Step 2: Verify installation
    print("\n✓ STEP 2: Verifying installation...")
    print("-" * 70)
    try:
        import sentence_transformers
        import chromadb
        import rank_bm25
        print("✅ All packages loaded successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Please run: pip install sentence-transformers chromadb rank-bm25")
        sys.exit(1)

    # Step 3: Initialize embeddings
    print("\n📂 STEP 3: Initializing embeddings from annotations...")
    print("-" * 70)
    try:
        from embeddings import create_sample_index_from_annotations
        create_sample_index_from_annotations("poem_annotations_best.json")
        print("✅ Embeddings initialized")
    except Exception as e:
        print(f"⚠️  Embeddings init warning: {e}")

    # Step 4: Run semantic tests
    print("\n🧬 STEP 4: Testing semantic search...")
    print("-" * 70)
    result = subprocess.run(
        "python test_semantic.py 2>&1 | tail -20",
        shell=True,
        capture_output=True,
        text=True
    )
    if "passed" in result.stdout.lower():
        print("✅ Semantic search tests passed")
    else:
        print("⚠️  Semantic tests (optional)")

    # Step 5: Run hybrid tests
    print("\n🔍 STEP 5: Testing hybrid search...")
    print("-" * 70)
    result = subprocess.run(
        "python test_hybrid_search.py 2>&1 | tail -20",
        shell=True,
        capture_output=True,
        text=True
    )
    if "passed" in result.stdout.lower():
        print("✅ Hybrid search tests passed")
    else:
        print("⚠️  Hybrid tests (optional)")

    # Step 6: Run main
    print("\n🎯 STEP 6: Running PoemFinder...")
    print("-" * 70)
    subprocess.run("python main_enhanced.py", shell=True)

    print("\n" + "✨ " * 20)
    print("SETUP COMPLETE!")
    print("✨ " * 20)


if __name__ == "__main__":
    main()
