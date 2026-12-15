# PoemFinder

AI-powered search engine for Arabic poetry. Ask in natural Arabic, for example *a sad Abbasid poem by Al-Mutanabbi about longing*, and PoemFinder finds matching poems from a dataset of over 2 million verses.

It combines classic filtering (poet, era, meter, rhyme) with semantic search by meaning and emotion.

## How it works

```
User query (Arabic)
      │
      ▼
1. Understand   Local LLM (ALLaM 7B via Ollama) extracts poet, era, meter, rhyme,
                type and emotion from the query, with rule-based fallbacks
      │
      ▼
2. Filter       Hard filters on the dataset (Polars) using the extracted metadata
      │
      ▼
3. Retrieve     Vector search in ChromaDB (multilingual-e5-large embeddings)
                + BM25 keyword scoring, blended 60% semantic / 40% keyword
      │
      ▼
4. Group        Individual verses are grouped back into full poems and ranked
```

## Highlights

- **Hybrid search:** semantic similarity and BM25 keyword ranking combined into one score.
- **Arabic-aware text handling:** normalizes letter variants and diacritics, so spelling differences don't break matches.
- **LLM query understanding:** turns a free-text question into structured filters, with confidence scoring and fallbacks when the model output is unreliable.
- **Model comparison mode:** runs several local LLMs on the same query and shows their extractions side by side.
- **Built for scale:** loads 2M+ verses with Polars, and indexing has progress bars and checkpoints so long runs can resume.

## Project structure

| File | Role |
| --- | --- |
| `main.py` | Interactive search loop and result display |
| `query_parser.py` | LLM-based query analysis with rule-based fallbacks |
| `hybrid_search.py` | Filtering, vector search, BM25 re-ranking and grouping |
| `embeddings.py` | ChromaDB vector index and embedding model |
| `csv_indexer.py` | Poet and metadata lookup (exact, case-insensitive, then partial match) |
| `data_manager.py` | Loads the dataset once with Polars |
| `arabic_utils.py` | Arabic text normalization |
| `build_full_index.py` | Builds the vector and keyword indexes |
| `config.py` | Paths, models and search settings |

More detail is in [PROJECT_GUIDE.md](PROJECT_GUIDE.md).

## Run it

Requirements: Python 3.10+ and [Ollama](https://ollama.com) running locally.

```bash
pip install -r requirements.txt
ollama pull iKhalid/ALLaM:7b

# Put the dataset at ./AraPoems_Dataset.csv (not included in this repo), then build the indexes:
python build_full_index.py 3

python main.py
```

## Built with

Python · Polars · ChromaDB · sentence-transformers · rank-bm25 · Ollama (ALLaM)
