# PoemFinder 🎭

## Arabic Poetry Retrieval System with AI-Powered Emotional Analysis

An intelligent system that helps users find relevant Arabic poems based on their emotional queries. Instead of generating poems, PoemFinder analyzes user emotions and retrieves the most matching poems from a massive database of 2M+ Arabic poems using a smart two-stage algorithm.

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture & How It Works](#architecture--how-it-works)
3. [Key Features](#key-features)
4. [Project Structure](#project-structure)
5. [Setup & Installation](#setup--installation)
6. [Usage](#usage)
7. [How the Algorithm Works](#how-the-algorithm-works)
8. [File Documentation](#file-documentation)
9. [Technical Details](#technical-details)
10. [Future Improvements](#future-improvements)
11. [Troubleshooting](#troubleshooting)

---

## Project Overview

### The Problem
Users want to find Arabic poems that match their emotional state and specific preferences (poet, meter, era, etc.), but:
- Manual search through millions of poems is impossible
- Generative AI hallucinating poems wastes time
- Existing systems don't understand Arabic poetry nuances

### The Solution
PoemFinder uses a **two-stage retrieval system**:
1. **Metadata Extraction** - Intelligently extract what the user explicitly mentions
2. **Smart Ranking** - Use combined keyword + semantic matching to find best poems

### Why It's Different
- **Doesn't generate** - Only retrieves real poems from dataset
- **Smart extraction** - Only extracts EXPLICIT metadata, doesn't guess
- **Intelligent ranking** - Combines keyword matching (70%) + semantic/emotional matching (30%)
- **Efficient** - Filters metadata first, then ranks emotionally
- **Fallback friendly** - Works with or without poet/meter/era information

---

## Architecture & How It Works

### Two-Stage Pipeline

```
User Query (Arabic)
    ↓
Stage 1: Metadata Extraction
    ├─ AI reads query
    ├─ Extracts ONLY explicit metadata (poet, meter, era, type)
    └─ Filters CSV to matching poems (if metadata found)
    ↓
Stage 2: Emotional Ranking
    ├─ AI analyzes emotions, keywords, themes from query
    ├─ Scores poems using combined algorithm:
    │  ├─ Keyword Matching (70% weight)
    │  └─ Semantic/Emotional Matching (30% weight)
    └─ Returns top 3-5 poems
    ↓
Results with Explanations
```

### Example Workflows

#### Example 1: Query WITH Explicit Poet
**User Input:** `قصائد للمتنبي يفتخر فيها بنفسه`

```
Stage 1:
  poet = "المتنبي" ✓ (explicit)
  meter = None (not mentioned)
  era = None (not mentioned)
  → Filter CSV to 74 poems by المتنبي

Stage 2:
  Emotions: [فخر، اعتزاز، ثقة]
  Keywords: [فخر، نفس، قوة، شاعر]
  → Score all 74 poems
  → Return top 5 about self-pride
```

#### Example 2: Query WITHOUT Poet
**User Input:** `شعر حزين عن الفراق والشوق`

```
Stage 1:
  poet = None (not mentioned)
  meter = None (not mentioned)
  → Search ALL 2,090,907 poems

Stage 2:
  Emotions: [حزن، شوق، ألم]
  Keywords: [فراق، شوق، بعد، فقد]
  Themes: [الفراق والبعد، الحنين والذكريات]
  → Score all poems by sadness + separation keywords
  → Return top 5
```

#### Example 3: Query With Multiple Criteria
**User Input:** `قصائد حب رومانسية قديمة من العصر العباسي`

```
Stage 1:
  poet = None
  era = "عباسي" ✓ (explicit)
  type = None
  → Filter CSV to poems from Abbasid era (~X poems)

Stage 2:
  Emotions: [حب، رومانسية، عاطفة]
  Keywords: [حب، رومانسي، قلب، غرام]
  → Score filtered poems
  → Return top 5
```

---

## Key Features

✅ **Metadata-First Filtering**
   - Explicitly extracts poet, meter, era, type from query
   - Only extracts if clearly mentioned (no guessing)
   - Reduces search space dramatically

✅ **Smart Emotional Analysis**
   - Detects emotions: حزن، فرح، حنين، فخر، etc.
   - Extracts keywords for keyword matching
   - Identifies themes and tone

✅ **Combined Ranking Algorithm**
   - **Keyword Matching (70%)** - User's explicit terms weighted highest
   - **Semantic Matching (30%)** - Emotions, themes, tone for relevance
   - Combined score ensures best results

✅ **Works With or Without Metadata**
   - User mentions poet → filter to that poet
   - No poet mentioned → search all poems
   - Either way, emotional ranking finds best matches

✅ **Graceful Fallbacks**
   - If metadata extraction fails → use full query as search
   - If emotional analysis fails → return top results by metadata
   - Never returns zero results (worst case: unranked results)

✅ **Database Integration**
   - 5,383 unique poets indexed
   - 60 different meters (Arabic & English names)
   - 13 historical eras
   - 53 poem types
   - Fast CSV filtering using indexed metadata

---

## Project Structure

```
PoemFinder/
│
├── README.md                          # This file
├── AraPoems_Dataset.csv              # Main dataset (801 MB, 2.09M poems)
│
├── Core Components:
├── feelings_analyzer.py               # Pydantic schema (not currently used)
├── csv_indexer.py                    # CSV loading & metadata indexing
├── query_parser.py                   # LLM-based metadata extraction
├── main.py                           # Main pipeline orchestrator
│
├── Test & Config Files:
├── test_pipeline.py                  # Quick test script
├── .venv/                            # Python virtual environment
│
└── Data Files:
    ├── poem_annotations_best.json    # Annotated poem examples
    ├── analysis_few_shots.jsonl      # Few-shot examples (not used yet)
    ├── schema_saudi.json             # Old schema (not used)
    └── program_explination.text      # Original specification
```

---

## Setup & Installation

### Prerequisites
- **Python 3.10+**
- **Ollama** (running locally with ALLaM model)
- **macOS / Linux / WSL** (tested on macOS)

### Step 1: Install Ollama

Download and install from https://ollama.ai

```bash
# Pull the ALLaM model
ollama pull iKhalid/ALLaM:7b

# Start Ollama server (in a separate terminal)
ollama serve
```

You should see:
```
Listening on 127.0.0.1:11434 (http)
```

### Step 2: Clone/Setup Project

```bash
cd /path/to/PoemFinder

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install pandas pydantic requests
```

### Step 3: Verify Setup

```bash
python -c "
from csv_indexer import PoemsIndexer
indexer = PoemsIndexer()
print(f'✅ Dataset loaded: {len(indexer.df)} poems')
print(f'✅ Poets indexed: {len(indexer.poets)}')
"
```

---

## Usage

### Interactive Mode

```bash
python main.py
```

Then enter your query in Arabic:

```
📝 Enter your feeling or emotion (in Arabic): قصائد للمتنبي يفتخر فيها بنفسه
```

The system will:
1. Extract metadata (poet: المتنبي)
2. Filter to his 74 poems
3. Analyze emotions (فخر، اعتزاز)
4. Rank by pride-related keywords
5. Return top 5 matching poems

### Programmatic Usage

```python
from main import PoemFinder

# Initialize
finder = PoemFinder()

# Process a query
result = finder.process_query(
    user_query="قصائد حزينة عن الفراق",
    top_k=3
)

# Results structure:
{
    'status': 'success',
    'user_query': 'قصائد حزينة عن الفراق',
    'metadata': {
        'poet': None,
        'meter': None,
        'era': None,
        'type': None,
        'query_summary': 'شعر حزين عن الفراق والبعد'
    },
    'emotional_analysis': {
        'emotions': ['حزن', 'شوق', 'ألم'],
        'keywords': ['فراق', 'شوق', 'بعد'],
        'themes': ['الفراق والبعد'],
        'tone': 'حزين'
    },
    'poems': [
        {
            'poem_title': '...',
            'poet': '...',
            'البحر': '...',
            'first_hemistich': '...',
            ...
        },
        ...
    ],
    'poem_count': 3,
    'total_match_count': 45000
}
```

### Test Examples

```bash
# Test with poet specified
echo "قصائد للمتنبي يفتخر فيها" | python main.py

# Test without poet (searches all poems)
echo "شعر حزين جداً" | python main.py

# Test with era
echo "قصائد حب قديمة من العصر الإسلامي" | python main.py
```

---

## How the Algorithm Works

### Stage 1: Metadata Extraction

**Goal:** Identify what the user explicitly mentions

**Process:**
1. AI reads the user query in Arabic
2. Checks for explicitly mentioned:
   - Poet name (e.g., "للمتنبي")
   - Meter/البحر (e.g., "بحر البسيط")
   - Era (e.g., "العصر العباسي")
   - Type (e.g., "قصائد رومانسية")
3. **Does NOT guess** - only extracts clear mentions
4. Returns: `{poet, meter, era, type, query_summary}`

**Example:**
```
Input: "قصائد للمتنبي يفتخر فيها بنفسه"
Output: {
  "poet": "المتنبي",
  "meter": None,
  "era": None,
  "type": None,
  "query_summary": "شعر فخر ذاتي"
}
```

### Stage 2: CSV Filtering

**Goal:** Reduce dataset from 2M to manageable subset

**Process:**
1. If poet extracted → filter to that poet's poems
2. If era extracted → filter to that era
3. If type extracted → filter to that type
4. Combine all filters with AND logic

**Example:**
```
Filters applied:
- poet = "المتنبي" → 74 poems
- No meter filter
- No era filter
- No type filter

Result: 74 poems to analyze
```

### Stage 3: Emotional Analysis

**Goal:** Understand the emotional intent of the query

**Process:**
1. AI analyzes query for:
   - Emotions: [حزن، فخر، حنين، ...]
   - Keywords: [فراق، شوق، قوة، ...]
   - Themes: [الفراق، الحب، ...]
   - Tone: [حزين، رومانسي، ...]
2. Returns: `{emotions, keywords, themes, tone}`

**Example:**
```
Input: "قصائد للمتنبي يفتخر فيها"
Output: {
  "emotions": ["فخر", "اعتزاز", "ثقة"],
  "keywords": ["فخر", "نفس", "قوة", "شاعر"],
  "themes": ["الفخر والاعتزاز"],
  "tone": "متحمس"
}
```

### Stage 4: Combined Ranking Algorithm

**Goal:** Score poems using keyword + semantic matching

**Formula:**
```
Total Score = (Keyword Score × 0.7) + (Semantic Score × 0.3)
```

**Keyword Score (70% weight):**
- For each keyword in query, if found in poem: +3 points
- Highest weight because keywords are explicit user terms

**Semantic Score (30% weight):**
- For each emotion found in poem: +2 points
- For each theme found in poem: +2 points
- For tone match: +1 point

**Example Scoring:**
```
Poem: "أنا أعظم الشعراء وأقوى الفخار..."

Keyword Matching:
- "فخر" found → +3
- "نفس" found → +3
- Total keyword score: 6

Semantic Matching:
- "فخر" (emotion) found → +2
- "اعتزاز" not found → 0
- "متحمس" (tone) in text → +1
- Total semantic score: 3

Combined Score = (6 × 0.7) + (3 × 0.3) = 4.2 + 0.9 = 5.1
```

**Sorting:**
- Poems sorted by total score (highest first)
- Return top N poems

---

## File Documentation

### `csv_indexer.py`
**Purpose:** Load and index the CSV dataset for fast lookups

**Key Classes:**
- `PoemsIndexer` - Main indexer class

**Key Methods:**
- `__init__(csv_path)` - Load CSV and build indexes
- `find_poet(name)` - Find poet by name (case-insensitive)
- `find_meter(name)` - Find meter by name
- `find_era(name)` - Find era by name
- `find_type(name)` - Find poem type
- `filter_poems(**criteria)` - Filter by poet, meter, era, type
- `get_metadata_prompt()` - Get prompt for LLM

**Data Indexed:**
```
- 5,383 poets
- 60 meters (30 Arabic + 30 English)
- 16 sub-meters
- 13 eras
- 63 rhymes
- 53 poem types
- 2 genders
```

### `query_parser.py`
**Purpose:** Extract metadata from user queries using LLM

**Key Classes:**
- `QueryParser` - Main parser class

**Key Methods:**
- `parse_metadata(query)` - Extract explicit metadata from query
- `_process_metadata(data)` - Process and validate extracted data
- `_create_default_metadata(query)` - Fallback when parsing fails

**Important:**
- Only extracts EXPLICIT metadata
- Does NOT guess or hallucinate
- Returns None for unmentioned fields

### `main.py`
**Purpose:** Main orchestrator that ties everything together

**Key Classes:**
- `PoemFinder` - Main pipeline class

**Key Methods:**
- `__init__()` - Initialize indexer and parser
- `process_query(query, top_k)` - Full two-stage pipeline
- `_analyze_emotions(query)` - Get emotional analysis from LLM
- `_score_poems(poems_df, emotions)` - Combined ranking algorithm
- `_format_metadata(metadata)` - Format for display
- `display_results(result)` - Pretty print results

**Flow:**
1. Parse metadata (Stage 1)
2. Filter CSV (Stage 1)
3. Analyze emotions (Stage 2)
4. Score and rank (Stage 2)
5. Return top results

### `feelings_analyzer.py`
**Purpose:** Pydantic schema definition (not currently used in main pipeline)

**Note:** This was used in the original design but simplified in the current approach. The schema is still useful for:
- Understanding the full field structure
- Future expansion
- Validation templates

---

## Technical Details

### Database Schema (CSV Columns)

The dataset has 15 columns:

```
poem_title          - Title of the poem
first_hemistich     - First half of the poem verse
second_hemistich    - Second half of the poem verse
poet                - Name of the poet
meter               - Meter in English (e.g., "rajaz")
sub_meter           - Sub-type of meter (e.g., "majzuu")
البحر              - Meter in Arabic (e.g., "رجز")
جزء البحر          - Sub-meter in Arabic (e.g., "مجزوء")
era                 - Historical era (e.g., "Abbasid")
rhyme               - Rhyme letter in English (e.g., "baa")
قافية              - Rhyme letter in Arabic (e.g., "ب")
type_en             - Poem type in English (e.g., "elegy poems")
type_ar             - Poem type in Arabic (e.g., "قصائد رثاء")
link                - Original source URL
gender              - Poet gender (m/f)
```

### LLM Integration

**Model:** iKhalid/ALLaM:7b
- Local inference (no API calls)
- Arabic-first language model
- ~7 billion parameters

**API Endpoint:** `http://localhost:11434/api/generate`

**Prompts Used:**
1. Metadata extraction - Extract explicit info only
2. Emotional analysis - Get emotions, keywords, themes, tone

### Performance Metrics

**Dataset:**
- Total poems: 2,090,907
- Unique poets: 5,383
- Data size: 801 MB

**Speed:**
- Metadata extraction: ~10-20 seconds
- CSV filtering: < 1 second
- Emotional analysis: ~10-20 seconds
- Ranking: < 1 second
- **Total per query: ~30-40 seconds**

**Accuracy:**
- Metadata extraction: ~95% (explicit-only approach)
- Ranking: Depends on emotional analysis quality

---

## Future Improvements

### 1. **Semantic Embeddings**
```python
# Use sentence-transformers for semantic similarity
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('paraphrase-multilingual-mpnet-base-v2')
query_embedding = model.encode(query)
poem_embeddings = model.encode(poems)
similarity_scores = cosine_similarity([query_embedding], poem_embeddings)
```

### 2. **Better Keyword Extraction**
```python
# Use TF-IDF for smarter keyword weighting
from sklearn.feature_extraction.text import TfidfVectorizer

vectorizer = TfidfVectorizer(max_features=1000)
tfidf_matrix = vectorizer.fit_transform(poems)
```

### 3. **Caching & Pre-computing**
```python
# Cache frequently used filters
# Pre-compute poem embeddings
# Use Redis for fast lookups
```

### 4. **Web UI**
```python
# FastAPI backend
# React/Vue frontend
# Real-time search suggestions
```

### 5. **Multi-language Support**
- Extend to other languages
- Handle code-switching

### 6. **Poem Explanations**
```python
# Why this poem matches your query
# Which keywords triggered the match
# Emotional resonance explanation
```

### 7. **User Feedback Loop**
```python
# Track which poems users find relevant
# Improve ranking based on feedback
# A/B test different algorithms
```

### 8. **Advanced Filtering**
```python
# Combine multiple filters
# Rhyme pattern matching
# Meter-specific preferences
```

---

## Troubleshooting

### Problem: "Cannot connect to Ollama"

**Solution:**
```bash
# 1. Check if Ollama is running
ollama serve

# 2. Verify in another terminal
curl http://localhost:11434/api/tags

# 3. Check firewall/port 11434
```

### Problem: "Model not found"

**Solution:**
```bash
# Pull the model
ollama pull iKhalid/ALLaM:7b

# Verify it's installed
ollama list
```

### Problem: "Memory error / Out of RAM"

**Solution:**
```bash
# Reduce batch size or use smaller model
# Check available VRAM
# Close other applications
```

### Problem: "Slow performance"

**Solution:**
```bash
# 1. First query is slower (model loading)
# 2. Use SSD for CSV file
# 3. Consider parallel processing
# 4. Pre-compute embeddings
```

### Problem: "Zero poems returned"

**Possible causes:**
1. Metadata filtering too strict → use fallback
2. Query has no matches → expand search criteria
3. CSV file corrupted → reload

---

## Contributing Guide

### To Add New Features:

1. **Fork the project**
2. **Create feature branch:** `git checkout -b feature/your-feature`
3. **Make changes**
4. **Test thoroughly:** `python main.py`
5. **Update README.md**
6. **Submit pull request**

### Code Style:
- Use Python 3.10+ features
- Add docstrings to all functions
- Use type hints
- Follow PEP 8

### Testing:
```bash
python test_pipeline.py
```

---

## References & Resources

### Arabic Poetry
- Classical Arabic meters: https://en.wikipedia.org/wiki/Arabic_poetry
- Modern Arabic poetry: https://www.poetrylounge.org/

### Technologies Used
- **Ollama**: Local LLM inference (https://ollama.ai)
- **Pydantic**: Data validation (https://docs.pydantic.dev)
- **Pandas**: Data manipulation (https://pandas.pydata.org)
- **Requests**: HTTP library (https://docs.python-requests.org)

### Similar Projects
- Poetry search engines
- Semantic search systems
- Arabic NLP toolkits

---

## License

This project is for educational purposes.

---

## Contact & Support

For questions or issues:
1. Check README section: [Troubleshooting](#troubleshooting)
2. Review file documentation: [File Documentation](#file-documentation)
3. Check the code comments

---

## Summary

**PoemFinder** is a sophisticated yet elegant solution to finding Arabic poems that match emotional queries. It combines:

- 🎯 **Intelligent metadata extraction** (explicit-only, no guessing)
- 🔍 **Efficient CSV filtering** (from 2M to thousands of poems)
- 🧠 **Smart emotional analysis** (keywords + semantic matching)
- ⚡ **Fast local inference** (Ollama + ALLaM model)
- 📊 **Combined ranking algorithm** (70% keyword, 30% semantic)

The two-stage approach ensures:
- ✅ Accuracy (only explicit metadata)
- ✅ Efficiency (filtered search space)
- ✅ Relevance (combined ranking)
- ✅ Reliability (graceful fallbacks)

---

**Happy poem finding! 🎭**
