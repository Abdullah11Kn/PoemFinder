# Quick Start: Semantic Search for PoemFinder

## 30-Second Setup

```bash
# 1. Dependencies already installed ✅
# 2. Initialize vector database (choose one)

# For testing with annotations (fast, 30 seconds):
python -c "from embeddings import create_sample_index_from_annotations; \
           create_sample_index_from_annotations('poem_annotations_best.json')"

# OR for full dataset (takes hours):
# python initialize_embeddings.py
```

## Basic Usage

### Option 1: Standalone Semantic Search

```python
from embeddings import SemanticSearchEngine

engine = SemanticSearchEngine(db_path="./chroma_db")

results = engine.semantic_search("قصيدة عن الحب", top_k=5)

for poem in results:
    print(f"{poem['first_hemistich']}")
    print(f"  {poem['poet']} - {poem['similarity_score']:.1%}")
```

### Option 2: Enhanced Pipeline (Recommended)

```python
from semantic_pipeline import EnhancedPoemFinder

finder = EnhancedPoemFinder(semantic_weight=0.3)

result = finder.process_query_enhanced(
    "قصيدة عن الحنين",
    top_k=5,
    use_semantic=True,
    use_metadata_filter=True
)

finder.display_enhanced_results(result)
```

### Option 3: With Metadata Filtering

```python
from embeddings import SemanticSearchEngine

engine = SemanticSearchEngine()

results = engine.semantic_search_with_metadata_filter(
    query="قصيدة جميلة",
    poet="أحمد شوقي",
    meter="الطويل",
    top_k=5
)
```

## Test Your Setup

```bash
python test_semantic.py
```

## Configuration

### Adjust Semantic Influence

```python
# 100% semantic (only meaning)
finder = EnhancedPoemFinder(semantic_weight=1.0)

# 50-50 blend
finder = EnhancedPoemFinder(semantic_weight=0.5)

# 30% semantic, 70% traditional ← Recommended
finder = EnhancedPoemFinder(semantic_weight=0.3)

# 0% semantic (pure traditional)
finder = EnhancedPoemFinder(semantic_weight=0.0)
```

## File Structure

```
PoemFinder/
├── embeddings.py                           # Core semantic engine
├── initialize_embeddings.py                # Build vector index
├── semantic_pipeline.py                    # Integrated pipeline
├── test_semantic.py                        # Test suite
├── SEMANTIC_SEARCH_GUIDE.md               # Full documentation
├── EMBEDDINGS_IMPLEMENTATION_SUMMARY.md   # Implementation details
├── QUICK_START.md                         # This file
│
├── chroma_db/                             # Vector database (created after init)
│   ├── duckdb.db
│   └── data.parquet
│
└── (existing PoemFinder files...)
```

## Common Tasks

### Initialize Database from Annotations

```python
from embeddings import create_sample_index_from_annotations

engine = create_sample_index_from_annotations(
    "poem_annotations_best.json",
    db_path="./my_chroma_db"
)

print(engine.get_collection_stats())
```

### Index CSV Dataset

```bash
python initialize_embeddings.py \
    --csv-path AraPoems_Dataset.csv \
    --db-path ./chroma_db \
    --batch-size 100
```

### Search with Statistics

```python
from embeddings import SemanticSearchEngine

engine = SemanticSearchEngine()
print(engine.get_collection_stats())
# Output:
# {
#   'collection_name': 'poems',
#   'total_poems': 42,
#   'model': 'intfloat/multilingual-e5-large',
#   'embedding_dimension': 384
# }

results = engine.semantic_search("قصيدة", top_k=3)
print(f"Found {len(results)} poems")
```

### Export Results to JSON

```python
import json
from embeddings import SemanticSearchEngine

engine = SemanticSearchEngine()
results = engine.semantic_search("الحب", top_k=10)

with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| **Import Error: sentence_transformers** | Run `pip install sentence-transformers` |
| **Import Error: chromadb** | Run `pip install chromadb` |
| **Model download slow** | First run downloads model (~1.2GB), then cached |
| **First query takes 30s** | Normal - model loads once, then fast |
| **Memory error during indexing** | Use `--batch-size 25` instead of 100 |
| **ChromaDB corrupted** | Delete `./chroma_db` folder and re-initialize |
| **Arabic text not displaying** | Add `import sys; sys.stdout.reconfigure(encoding='utf-8')` |

## Performance Notes

| Operation | Time | Notes |
|-----------|------|-------|
| Model load | 30s | Once per session |
| Index 1K poems | 10s | ~10ms per poem |
| Single query | 100-200ms | After model load |
| Index 2M poems | 30-40h | CPU (parallelizable) |

## Next Steps

1. **Test**: `python test_semantic.py`
2. **Explore**: Try semantic search on annotations
3. **Scale**: Index full CSV dataset when ready
4. **Integrate**: Use `EnhancedPoemFinder` in your application
5. **Tune**: Adjust `semantic_weight` for your use case

## Architecture

```
Query
  ↓
[1] Metadata Extraction (optional)
  └→ Filter by poet, meter, era
  ↓
[2] Emotional Analysis (LLM)
  └→ Extract emotions, tone, themes
  ↓
[3] Semantic Search (E5 + ChromaDB)
  └→ Find similar meanings
  ↓
Combined Ranking
  └→ Weight: semantic + emotional
  ↓
Results
```

## API Reference

### SemanticSearchEngine

```python
from embeddings import SemanticSearchEngine

engine = SemanticSearchEngine(
    model_name="intfloat/multilingual-e5-large",
    db_path="./chroma_db",
    collection_name="poems"
)

# Methods:
engine.embed_text(text: str)                    # Single embedding
engine.embed_texts(texts: List[str])            # Batch embeddings
engine.index_poems(df, batch_size=100)          # Index from DataFrame
engine.semantic_search(query, top_k=5)          # Simple search
engine.semantic_search_with_metadata_filter(
    query, poet=None, meter=None, era=None
)                                               # Filtered search
engine.get_collection_stats()                   # Database info
engine.persist()                                # Save to disk
```

### EnhancedPoemFinder

```python
from semantic_pipeline import EnhancedPoemFinder

finder = EnhancedPoemFinder(
    dataset_path="AraPoems_Dataset.csv",
    semantic_weight=0.3,
    semantic_db_path="./chroma_db"
)

# Methods:
result = finder.process_query_enhanced(
    user_query,
    top_k=5,
    use_semantic=True,
    use_metadata_filter=True
)
finder.display_enhanced_results(result)
```

## Further Reading

- **Full Guide**: `SEMANTIC_SEARCH_GUIDE.md`
- **Implementation Details**: `EMBEDDINGS_IMPLEMENTATION_SUMMARY.md`
- **Test Examples**: `test_semantic.py`

---

**Ready to search semantically!** 🚀
