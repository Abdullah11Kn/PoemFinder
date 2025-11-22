"""
PoemFinder Configuration
Centralizes all paths, model names, and constants.
"""

import os
from pathlib import Path

# Base Directory
BASE_DIR = Path(__file__).parent.absolute()

# Data Paths
DATASET_PATH = BASE_DIR / "AraPoems_Dataset.csv"
CHROMA_DB_PATH = BASE_DIR / "chroma_db"
BM25_INDEX_PATH = BASE_DIR / "bm25_index.pkl"
ANNOTATIONS_PATH = BASE_DIR / "poem_annotations_best.json"

# Model Settings
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "iKhalid/ALLaM:7b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EMBEDDING_MODEL = "intfloat/multilingual-e5-large"

# Search Settings
DEFAULT_TOP_K = 5
SEMANTIC_WEIGHT = 0.6  # 60% Semantic, 40% Keyword
FETCH_MULTIPLIER = 10  # Fetch 10x candidates for grouping
SIMILARITY_THRESHOLD = 0.8  # Minimum similarity score
BM25_TOP_K = 100  # Number of BM25 results to re-rank

# Column Name Mappings (for bilingual support)
COLUMN_NAMES = {
    'poet_en': 'poet',
    'poet_ar': 'الشاعر',
    'meter_en': 'meter',
    'meter_ar': 'البحر',
    'era_en': 'era',
    'era_ar': 'العصر',
    'rhyme_en': 'rhyme',
    'rhyme_ar': 'قافية',
    'type_en': 'type',
    'type_ar': 'النوع',
    'gender_en': 'gender',
    'gender_ar': 'الجنس',
}

# System Settings
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
