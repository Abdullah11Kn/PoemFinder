# Complete Testing Guide for PoemFinder

## Phase 0: Environment Setup

### Step 1: Verify Python and Install Dependencies

```bash
# Check Python version (need 3.10+)
python --version

# Install all dependencies in one command
pip install sentence-transformers chromadb rank-bm25 pandas scikit-learn
```

**Expected output:**
```
Successfully installed sentence-transformers-5.1.2 chromadb-1.3.5 rank-bm25-0.2.2 ...
```

### Step 2: Verify Installation

```bash
python -c "import sentence_transformers; import chromadb; import rank_bm25; print('✅ All dependencies installed')"
```

**Expected output:**
```
✅ All dependencies installed
```

---

## Phase 1: Test Embeddings Module (Semantic Search)

### Step 3: Initialize Embeddings from Annotations (Quick Test - 30 seconds)

```bash
python -c "
from embeddings import create_sample_index_from_annotations
print('Creating sample index...')
engine = create_sample_index_from_annotations('poem_annotations_best.json')
print('✅ Embeddings initialized!')
print(engine.get_collection_stats())
"
```

**Expected output:**
```
Creating sample index...
Loading embedding model: intfloat/multilingual-e5-large...
Model loaded. Embedding dimension: 384
Loading annotations from poem_annotations_best.json...
Indexing 1 poems into ChromaDB...
  Indexed 1/1 poems...
Successfully indexed 1 poems.
✅ Embeddings initialized!
{'collection_name': 'poems', 'total_poems': 1, ...}
```

### Step 4: Test Semantic Search

```bash
python -c "
from embeddings import SemanticSearchEngine

print('Testing semantic search...')
engine = SemanticSearchEngine(db_path='./chroma_db')
results = engine.semantic_search('قصيدة عن الجنود والعزة', top_k=3)
print(f'✅ Found {len(results)} results')
for r in results:
    print(f'  - {r[\"first_hemistich\"][:50]}...')
"
```

**Expected output:**
```
Testing semantic search...
Found X results
  - (poem text preview)
  - (poem text preview)
```

---

## Phase 2: Test Hybrid Search Engine (Phase 3)

### Step 5: Initialize Hybrid Search Engine

```bash
python -c "
from hybrid_search import HybridSearchEngine
from embeddings import create_sample_index_from_annotations

print('Initializing hybrid search engine...')
create_sample_index_from_annotations('poem_annotations_best.json')
engine = HybridSearchEngine(enable_bm25=True)
print('✅ Hybrid engine ready!')
print(f'Statistics: {engine.get_statistics()}')
"
```

**Expected output:**
```
Initializing hybrid search engine...
Loading poems CSV for hard filtering...
Initializing semantic search engine...
Initializing BM25 for keyword boosting...
BM25 index built...
✅ Hybrid engine ready!
Statistics: {...}
```

### Step 6: Test Three-Step Hybrid Search

```bash
python -c "
from hybrid_search import HybridSearchEngine
from embeddings import create_sample_index_from_annotations

create_sample_index_from_annotations('poem_annotations_best.json')
engine = HybridSearchEngine(enable_bm25=True)

# Test with LLM-like output
llm_output = {
    'user_query': 'قصيدة عن الجنود والعزة',
    'search_query': 'جنود عزة شجاعة',
    'era_preference': 'Any',
    'poetic_theme': None,
    'keywords': ['جنود', 'عزة', 'شجاعة']
}

print('Running hybrid search...')
results = engine.search(llm_output, top_k=3, alpha=0.6)
print(f'✅ Found {len(results)} results')
"
```

**Expected output:**
```
Running hybrid search...
==============================================================================
HYBRID SEARCH - THREE STAGES
==============================================================================

📊 STEP A: Hard Filtering
After filtering: X poems

🔍 STEP B: Vector Search
Vector search returned: X candidates

⚡ STEP C: Keyword Boosting (BM25)
After keyword boost: X results

✅ Found X results
```

---

## Phase 3: Run Full Test Suites

### Step 7: Run Semantic Search Tests

```bash
python test_semantic.py
```

**Expected output:**
```
==============================================================================
SEMANTIC SEARCH TESTING SUITE
==============================================================================

TEST 1: Semantic Search from Annotations
...
✅ PASSED

TEST 2: Enhanced Pipeline Integration
...
✅ PASSED

TEST 3: Model Capabilities Test
...
✅ PASSED

==============================================================================
TEST SUMMARY
==============================================================================
Semantic Search from Annotations: ✅ PASSED
Enhanced Pipeline Test: ✅ PASSED
Model Capabilities Test: ✅ PASSED

Total: 3/3 tests passed
```

### Step 8: Run Hybrid Search Tests

```bash
python test_hybrid_search.py
```

**Expected output:**
```
==============================================================================
HYBRID SEARCH ENGINE TEST SUITE
==============================================================================

TEST 1: Basic Hybrid Search
...
✅ Test passed! Found X results

TEST 2: Hard Filtering (Step A)
...
✅ Hard filtering test passed

TEST 3: Alpha Weighting (Semantic vs Keyword)
...
✅ Alpha weighting test passed

TEST 4: Step-by-Step Process
...
✅ Step-by-step test passed

TEST 5: Engine Statistics
...
✅ Statistics test passed

TEST 6: Complete SearchPipeline
...
✅ Pipeline test passed

==============================================================================
TEST SUMMARY
==============================================================================
Basic Hybrid Search: ✅ PASSED
Hard Filtering (Step A): ✅ PASSED
Alpha Weighting: ✅ PASSED
Step-by-Step Process: ✅ PASSED
Statistics: ✅ PASSED
SearchPipeline: ✅ PASSED

Total: 6/6 tests passed
```

---

## Phase 4: Manual Interactive Testing

### Step 9: Interactive Semantic Search

```bash
python
```

Then in Python:

```python
from embeddings import SemanticSearchEngine
from embeddings import create_sample_index_from_annotations

# Initialize
create_sample_index_from_annotations('poem_annotations_best.json')
engine = SemanticSearchEngine()

# Test various queries
queries = [
    "قصيدة عن الحب والعاطفة",
    "شعر حماسي عن الشجاعة",
    "قصيدة جميلة عن الطبيعة",
    "شعر حزين عن الفقد",
]

for query in queries:
    print(f"\n🔍 Query: {query}")
    results = engine.semantic_search(query, top_k=2)
    for idx, r in enumerate(results, 1):
        print(f"  {idx}. {r['first_hemistich']}")
        print(f"     Similarity: {r['similarity_score']:.2%}")

exit()
```

### Step 10: Interactive Hybrid Search

```bash
python
```

Then in Python:

```python
from hybrid_search import HybridSearchEngine
from embeddings import create_sample_index_from_annotations

# Setup
create_sample_index_from_annotations('poem_annotations_best.json')
engine = HybridSearchEngine(enable_bm25=True)

# Test with different alphas
llm_output = {
    'user_query': 'قصيدة عن الحب',
    'search_query': 'حب ورومانسية',
    'era_preference': 'Any',
    'poetic_theme': None,
    'keywords': ['حب', 'عشق', 'قلب']
}

print("Testing different alpha values:\n")

for alpha in [0.3, 0.6, 1.0]:
    label = "Keyword-Heavy" if alpha == 0.3 else "Balanced" if alpha == 0.6 else "Pure Semantic"
    results = engine.search(llm_output, top_k=1, alpha=alpha)
    if results:
        print(f"α={alpha} ({label}): {results[0]['first_hemistich'][:50]}...")

exit()
```

---

## Phase 5: Full Dataset Testing (Optional - Takes Hours)

### Step 11: Initialize Full Dataset (OPTIONAL)

**⚠️ This takes 30-40 hours! Only do if you want full search capability.**

```bash
# For testing: index first 10,000 poems (takes 10 minutes)
python initialize_embeddings.py --sample 10000

# OR for full dataset (takes 30-40 hours)
python initialize_embeddings.py
```

Then you can search the full dataset:

```bash
python
```

```python
from hybrid_search import HybridSearchEngine

# Will use much larger index
engine = HybridSearchEngine()
print(engine.get_statistics())  # Shows millions of poems

# Same search interface
llm_output = {
    'search_query': 'قصيدة عن الحب',
    'era_preference': 'Any',
    'keywords': ['حب', 'عشق']
}

results = engine.search(llm_output, top_k=10)
print(f"Found {len(results)} poems")

exit()
```

---

## Expected Test Results Summary

| Test | Duration | Expected Status |
|------|----------|-----------------|
| Environment setup | 2-5 min | ✅ PASS |
| Embeddings init (sample) | 30 sec | ✅ PASS |
| Semantic search test | 5 sec | ✅ PASS |
| Hybrid engine init | 10 sec | ✅ PASS |
| Hybrid search (3 steps) | 500ms | ✅ PASS |
| test_semantic.py | 2 min | ✅ PASS (3/3) |
| test_hybrid_search.py | 3 min | ✅ PASS (6/6) |
| Full dataset init | 30-40 hrs | ✅ PASS |
| Full dataset search | 500ms | ✅ PASS |

---

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'chromadb'`

**Solution:**
```bash
pip install chromadb sentence-transformers rank-bm25
```

### Issue: `Model download slow on first run`

**Normal behavior** - E5-Large (~1.2GB) downloads once and is cached. Subsequent runs are instant.

### Issue: `No results found`

**Check:**
1. Annotations file exists: `ls poem_annotations_best.json`
2. CSV exists: `ls AraPoems_Dataset.csv`
3. ChromaDB initialized: `ls chroma_db/`

### Issue: Memory exceeded during full dataset indexing

**Solution:**
```bash
# Use smaller batch size
python initialize_embeddings.py --batch-size 25 --sample 10000
```

### Issue: Arabic text displays as garbled

**Solution:**
```bash
export PYTHONIOENCODING=utf-8
python test_hybrid_search.py
```

---

## Quick Test Command (Run All Tests at Once)

```bash
#!/bin/bash
echo "🧪 Testing PoemFinder - Complete Suite"
echo "========================================"

echo -e "\n1️⃣  Environment Setup..."
python -c "import sentence_transformers; import chromadb; import rank_bm25; print('✅')" || exit 1

echo -e "\n2️⃣  Embeddings Initialization..."
python -c "from embeddings import create_sample_index_from_annotations; create_sample_index_from_annotations('poem_annotations_best.json'); print('✅')" || exit 1

echo -e "\n3️⃣  Semantic Search Test..."
python test_semantic.py 2>&1 | grep "tests passed" || exit 1

echo -e "\n4️⃣  Hybrid Search Test..."
python test_hybrid_search.py 2>&1 | grep "tests passed" || exit 1

echo -e "\n✨ All tests passed!"
```

Save as `run_all_tests.sh` and run:
```bash
chmod +x run_all_tests.sh
./run_all_tests.sh
```

---

## What Gets Tested

### ✅ Semantic Search (embeddings.py)
- Model loading
- Text embedding
- ChromaDB storage
- Vector similarity search
- Metadata filtering

### ✅ Hybrid Search (hybrid_search.py)
- Hard filtering (Step A)
- Vector search on filtered set (Step B)
- BM25 keyword boosting (Step C)
- Score combination
- Full pipeline

### ✅ Integration
- LLM output compatibility
- End-to-end pipeline
- Error handling
- Statistics

---

## Success Criteria

✅ **Pass all tests**: test_semantic.py + test_hybrid_search.py
✅ **No import errors**: All modules load correctly
✅ **Results returned**: Queries return relevant poems
✅ **Scores calculated**: Similarity and keyword scores present
✅ **Performance**: Searches complete in < 1 second

---

**Ready to test?** Start with **Step 1: Environment Setup** ⬆️
