# 🚀 POEMFINDER - START HERE

## ⚡ Quick Start (One Command)

```bash
python run.py
```

**This automatically:**
- ✅ Installs all dependencies
- ✅ Initializes embeddings
- ✅ Runs all tests
- ✅ Starts the full system

---

## 📊 What You Get

### Complete Three-Phase Pipeline

```
Phase 1: Query Input
    ↓
Phase 2: LLM Analysis (ALLaM)
  - Metadata extraction
  - Emotional analysis
  - Keyword extraction
    ↓
Phase 3: Hybrid Retrieval
  STEP A: Hard Filter (era, theme)
  STEP B: Vector Search (semantic E5-Large)
  STEP C: Keyword Boost (BM25)
    ↓
Results with Scores
```

---

## 📁 Files to Use

| File | Purpose |
|------|---------|
| `run.py` | **START HERE** - Auto setup & run |
| `main_enhanced.py` | Complete integrated system |
| `test_semantic.py` | Test semantic search |
| `test_hybrid_search.py` | Test hybrid retrieval |

---

## 🚀 Three Ways to Run

### Option 1: Automatic (Easiest)
```bash
python run.py
```

### Option 2: Manual 5 Minutes
```bash
pip install sentence-transformers chromadb rank-bm25 pandas scikit-learn
python -c "from embeddings import create_sample_index_from_annotations; create_sample_index_from_annotations('poem_annotations_best.json')"
python main_enhanced.py
```

### Option 3: If Already Installed
```bash
python main_enhanced.py
```

---

## ✅ What Gets Tested

- ✅ Semantic search module
- ✅ Hybrid search engine (Phase 3)
- ✅ Hard filtering (Step A)
- ✅ Vector search (Step B)
- ✅ BM25 keyword boosting (Step C)
- ✅ Complete pipeline integration

---

## 📈 Performance

- First run: 5 minutes (one-time setup)
- Queries after: < 1 second
- Full dataset: Optional (30-40 hours for 2M poems)

---

## 🎯 Features

✅ Phase 1-2-3 complete pipeline
✅ Semantic search (E5-Large model)
✅ Hybrid retrieval (hard filter + vector + keyword)
✅ Fallback modes (works without dependencies)
✅ Full documentation
✅ Comprehensive tests
✅ Local processing (no cloud)

---

## 🎬 Ready? Just Run:

```bash
python run.py
```

**That's it! Everything else is automatic.** 🎉
