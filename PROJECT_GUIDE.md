# PoemFinder - AI-Powered Arabic Poem Search

## Overview

PoemFinder is an advanced search engine for Arabic poetry that combines **Traditional Search** (filtering by poet, era, meter) with **Semantic AI Search** (searching by meaning, emotion, and rhyme).

It uses a **Hybrid Pipeline** to deliver the best results:

1.  **Understanding**: An LLM (ALLaM) analyzes your query to extract metadata (Poet, Era, Rhyme) and keywords.
2.  **Filtering**: It strictly filters the dataset (e.g., only "Abbasid" era poems).
3.  **Vector Search**: It finds poems with similar _meaning_ using a Vector Database (ChromaDB).
4.  **Grouping**: It groups individual verses into full poems for display.

## How to Run

### Prerequisites

- Python 3.10+
- Dependencies installed (`pip install -r requirements.txt`)
- Ollama running locally (for AI analysis)

### Start the Program

Run the main script to enter the interactive search mode:

```bash
python3 main.py
```

### Rebuilding the Index

If you modify the dataset or need to rebuild the search indices:

```bash
python3 build_full_index.py 3
```

_(Option 3 builds both the Keyword Index and Vector Database)_

### Running the UI

The project includes a modern React UI located in the `ui(poem-finder)` directory.

**Prerequisites:**
- Node.js (v18 or higher recommended)
- NPM (comes with Node.js)

**Steps:**
1. Navigate to the UI directory:
   ```bash
   cd ui(poem-finder)
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
4. Open your browser at `http://localhost:5173`

*Note: Make sure the API server is running (`python api_server.py`) in a separate terminal.*

## Project Structure & File Descriptions

Here is a detailed explanation of what each file in the project does:

### 🚀 Core Application
- **`main_enhanced.py`**: The enhanced main entry point. It runs the interactive loop, handles user input, coordinates the search pipeline, and displays the final results (including fetching full poem text) with improved scoring and display logic.
- **`config.py`**: Central configuration file. Stores all file paths, model names (e.g., "iKhalid/ALLaM:7b"), search parameters, and bilingual column mappings. Change settings here to affect the whole app.

### 🧠 Logic & Intelligence
- **`query_parser.py`**: The "Brain" of the operation. It uses the LLM (via Ollama) to analyze your query and extract metadata (Poet, Era, Meter, Rhyme, Emotions). It features a robust hybrid merge strategy with confidence scoring and rule-based fallbacks.
- **`hybrid_search.py`**: The "Engine". It orchestrates the search process with enhanced robustness:
    1.  **Validation**: Sanitizes LLM output to prevent crashes.
    2.  **Hard Filtering**: Filters the dataset by Poet/Era/Rhyme.
    3.  **Vector Search**: Finds poems with similar meaning using ChromaDB.
    4.  **Keyword Boosting**: Ranks results using BM25 (keyword matching) with optimized edge-case handling.
    5.  **Grouping**: Groups individual verses into full poems.
- **`embeddings.py`**: Manages the Vector Database (ChromaDB). Handles loading the embedding model (`intfloat/multilingual-e5-large`) and converting text into vectors. Now includes **progress bars (tqdm)** and **checkpointing** for reliable indexing.
- **`csv_indexer.py`**: A helper module that handles the "Traditional" search logic. Now features a **unified 3-level fallback** (Exact -> Case-insensitive -> Partial) for finding poets and metadata, ensuring consistent and accurate lookups.

### 💾 Data Management
- **`data_manager.py`**: A Singleton class that efficiently loads the huge CSV dataset (2M+ poems) into memory using **Polars** (a super-fast DataFrame library). It ensures the data is loaded only once.
- **`AraPoems_Dataset.csv`**: The massive source dataset containing over 2 million Arabic poem verses.
- **`chroma_db/`**: The folder containing the pre-computed Vector Index (the "Semantic Brain").
- **`bm25_index.pkl`**: The pre-computed Keyword Index (for fast keyword matching).

### 🛠️ Tools & Setup
- **`build_full_index.py`**: A utility script to rebuild the indices. Run this if you change the dataset. It builds both the Vector Index (ChromaDB) and the Keyword Index (BM25).
- **`requirements.txt`**: Lists all the Python libraries required to run the project.
