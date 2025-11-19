# Semantic Search for PoemFinder

## Overview

The semantic search module adds powerful multilingual semantic understanding to PoemFinder using the **intfloat/multilingual-e5-large** embedding model and **ChromaDB** vector database.

### Why Semantic Search?

Traditional keyword matching can miss poems that are semantically similar but use different words. Semantic search understands the **meaning** of queries and documents:

- Query: "قصيدة عن الحنين" (poem about longing)
- Traditional match: Finds only poems with exactly "الحنين"
- Semantic match: Finds poems about nostalgia, missing loved ones, past memories, etc.

## Architecture

### Three-Stage Pipeline

```
User Query
    ↓
STAGE 1: Metadata Extraction & Filtering
    (Optional: Filter by poet, meter, era, type)
    ↓
STAGE 2: Emotional Analysis (LLM)
    (Extract emotions, tone, themes)
    ↓
STAGE 3: Semantic Search (E5-Large + ChromaDB)
    (Find semantically similar poems)
    ↓
Results: Combined scoring (semantic + emotional + metadata)
```

### Models & Databases

| Component | Details |
|-----------|---------|
| **Embedding Model** | `intfloat/multilingual-e5-large` (384 dimensions) |
| **Vector Database** | ChromaDB (persistent, local) |
| **Similarity Metric** | Cosine distance |
| **Supported Languages** | Arabic, English, 100+ others (multilingual) |

## Installation & Setup

### 1. Install Dependencies

```bash
pip install sentence-transformers chromadb
```

Already installed if you ran the full setup. Check:

```bash
python -c "import sentence_transformers, chromadb; print('✅ Dependencies installed')"
```

### 2. Initialize ChromaDB

#### Option A: Index Full Dataset (2M+ poems)

```bash
# This will take time (estimate: 2-4 hours depending on hardware)
python initialize_embeddings.py
```

Options:
```bash
# Index first 10,000 poems (for testing)
python initialize_embeddings.py --sample 10000

# Custom paths
python initialize_embeddings.py \
    --csv-path /path/to/AraPoems_Dataset.csv \
    --db-path /path/to/chroma_storage \
    --batch-size 50
```

#### Option B: Index Sample Data

```bash
# Create index from annotation examples (quick test)
python -c "from embeddings import create_sample_index_from_annotations; \
           create_sample_index_from_annotations('poem_annotations_best.json')"
```

### 3. Verify Installation

```bash
python test_semantic.py
```

This runs:
- ✅ Semantic search on annotations
- ✅ Model capabilities test
- ✅ Multilingual support verification

## Usage

### Basic Semantic Search

```python
from embeddings import SemanticSearchEngine

# Initialize engine (loads pre-built index)
engine = SemanticSearchEngine(db_path="./chroma_db")

# Simple search
query = "قصيدة عن الحنين والذكريات"
results = engine.semantic_search(query, top_k=5)

for poem in results:
    print(f"{poem['first_hemistich']}")
    print(f"  Poet: {poem['poet']}")
    print(f"  Similarity: {poem['similarity_score']:.2%}")
```

### With Metadata Filtering

```python
# Search only poems by specific poet
results = engine.semantic_search_with_metadata_filter(
    query="قصيدة حماسية",
    top_k=5,
    poet="أحمد شوقي"
)

# Or by meter
results = engine.semantic_search_with_metadata_filter(
    query="شعر جميل",
    meter="الطويل",
    era="العصر_الحديث"
)
```

### Enhanced Pipeline (Recommended)

The `EnhancedPoemFinder` combines all three stages:

```python
from semantic_pipeline import EnhancedPoemFinder

# Initialize (requires CSV dataset + Ollama for emotional analysis)
finder = EnhancedPoemFinder(
    dataset_path="AraPoems_Dataset.csv",
    semantic_db_path="./chroma_db",
    semantic_weight=0.3  # 30% semantic, 70% traditional
)

# Process query with all stages
result = finder.process_query_enhanced(
    user_query="أبحث عن قصيدة تحكي عن الفخر والعزة",
    top_k=5,
    use_semantic=True,
    use_metadata_filter=True
)

# Display results
finder.display_enhanced_results(result)
```

## Configuration

### Semantic Weight

Controls how much semantic similarity influences final ranking:

```python
# 100% semantic (only meaning matters)
finder = EnhancedPoemFinder(semantic_weight=1.0)

# 50-50 blend
finder = EnhancedPoemFinder(semantic_weight=0.5)

# 30% semantic, 70% emotional+metadata
finder = EnhancedPoemFinder(semantic_weight=0.3)  # Recommended

# 0% semantic (traditional method)
finder = EnhancedPoemFinder(semantic_weight=0.0)
```

### Database Configuration

```python
from embeddings import SemanticSearchEngine

# Use different storage location
engine = SemanticSearchEngine(
    db_path="/large-storage/poem_vectors",
    collection_name="arabic_poems"
)

# Cosine distance is default and best for text
# ChromaDB automatically optimizes with HNSW index
```

## Performance & Memory

### Embedding Time (First Run)

| Dataset Size | Estimated Time | Hardware |
|--------------|----------------|----------|
| 1,000 poems | 1-2 minutes | CPU |
| 10,000 poems | 10-15 minutes | CPU |
| 100,000 poems | 2-3 hours | CPU |
| 2,000,000 poems | 30-40 hours | CPU / 4-6 hours GPU |

**Tip:** Use GPU-enabled machine for full dataset:
```bash
pip install sentence-transformers[torch-gpu]
```

### Query Time

- **Per-query latency**: 50-200ms (after index built)
- **Memory usage**: ~2GB for 2M poems in ChromaDB
- **Index size on disk**: ~6-8GB for 2M poems

### Optimization Tips

1. **Batch size**: Larger batches faster but use more memory
   ```python
   engine.index_poems(df, batch_size=200)  # Increase if RAM available
   ```

2. **Top-K parameter**: Getting 100 results faster than processing
   ```python
   results = engine.semantic_search(query, top_k=100)
   ```

3. **Persistence**: Only needed after indexing
   ```python
   engine.persist()  # Write to disk
   ```

## Advanced Usage

### Custom Embeddings

```python
from sentence_transformers import SentenceTransformer

# Use different model (if needed)
model = SentenceTransformer("intfloat/multilingual-e5-base")  # Smaller, faster
embedding = model.encode("نص عربي")
```

### Batch Processing

```python
queries = [
    "قصيدة عن الحب",
    "شعر حماسي",
    "قصيدة عن الطبيعة"
]

for query in queries:
    results = engine.semantic_search(query, top_k=3)
    print(f"Query: {query}")
    print(f"Found {len(results)} matches\n")
```

### Export Results

```python
import json

results = engine.semantic_search(query, top_k=10)

# Save as JSON
with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
```

## Troubleshooting

### Issue: ChromaDB not loading

```bash
# Delete corrupted database and rebuild
rm -rf ./chroma_db
python initialize_embeddings.py --sample 100
```

### Issue: Slow first query

**Normal behavior:** First query loads model (~30 seconds)
```python
# Solution: Pre-warm the model
engine = SemanticSearchEngine()
_ = engine.semantic_search("test", top_k=1)  # Warms up
```

### Issue: Memory exceeded during indexing

```bash
# Use smaller batch size
python initialize_embeddings.py --batch-size 25  # Instead of 100
```

### Issue: Arabic text not encoding properly

```python
# Ensure UTF-8 encoding
import sys
sys.stdout.reconfigure(encoding='utf-8')

results = engine.semantic_search("قصيدة عربية")
```

## How It Works

### Query Processing

```
User Query: "قصيدة عن الحنين والفقد"
    ↓
Embedding with E5-Large:
  - Add prefix: "query: قصيدة عن الحنين والفقد"
  - Get 384-dimensional vector
    ↓
Search in ChromaDB:
  - Find closest vectors using cosine distance
  - Return top-K results with scores
    ↓
Combine with Metadata:
  - Add poet, meter, era info
  - Calculate similarity scores (0-1)
```

### Multilingual Understanding

The E5-Large model understands Arabic **and** cross-lingual meaning:

```python
# These will find similar poems (multilingual semantic matching)
results = engine.semantic_search("poem about love", top_k=5)
results = engine.semantic_search("قصيدة عن الحب", top_k=5)
results = engine.semantic_search("poème sur l'amour", top_k=5)
```

## Comparison with Traditional Search

| Aspect | Traditional | Semantic |
|--------|-----------|----------|
| Word matching | Exact/fuzzy | Meaning-based |
| Language understanding | No | Yes |
| Cross-language | No | Yes |
| Finds variations | Limited | Excellent |
| Speed | Fast | Medium (200ms) |
| Privacy | Local | Local (ChromaDB) |

## Further Reading

- **E5 Model**: [intfloat/multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large)
- **ChromaDB Docs**: [docs.trychroma.com](https://docs.trychroma.com)
- **Sentence Transformers**: [sbert.net](https://www.sbert.net/)

## Examples

### Example 1: Find poems with similar themes

```python
engine = SemanticSearchEngine()

# Topic exploration
topics = [
    "الحب والعاطفة",
    "الحرب والشجاعة",
    "الطبيعة والجمال",
    "الشوق والحنين"
]

for topic in topics:
    results = engine.semantic_search(topic, top_k=3)
    print(f"\n📖 {topic}:")
    for r in results:
        print(f"  - {r['first_hemistich']} ({r['poet']})")
```

### Example 2: Enhanced pipeline with Ollama

```python
from semantic_pipeline import EnhancedPoemFinder

finder = EnhancedPoemFinder(
    semantic_weight=0.4  # Give semantic search more weight
)

# Full three-stage search
result = finder.process_query_enhanced(
    "أشعر بالحزن العميق، أريد قصيدة حزينة",
    top_k=10,
    use_semantic=True,
    use_metadata_filter=True
)

finder.display_enhanced_results(result)
```

## Best Practices

1. **Always call `engine.persist()`** after indexing to save to disk
2. **Use semantic_weight=0.3-0.4** for balanced results
3. **Consider metadata filters** to narrow search space for known criteria
4. **Batch embeddings** during indexing for better performance
5. **Monitor memory** when indexing large datasets
6. **Test on samples first** before full dataset indexing

---

**Ready to enhance your poetry search!** 📖✨
