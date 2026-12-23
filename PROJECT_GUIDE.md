# 📜 Qwafi.AI (PoemFinder) - Project Guide

**Qwafi.AI** is an intelligent, full-stack web application for searching Arabic poetry. It combines the power of Large Language Models (LLMs) with traditional search methods to understand the *meaning* and *feeling* behind a user's query, not just keywords.

---

## 🏗️ Architecture

The project is built as a modern **Hybrid App**:

### 1. Frontend (UI)
- **Tech**: React 19, TypeScript, Vite, Tailwind CSS.
- **Location**: `ui(poem-finder)/`
- **Features**:
  - **Responsive Design**: Mobile-first layout with smooth animations.
  - **Progressive Loading**: Shows raw LLM answer first, then full poem results.
  - **Feedback System**: Users can Like, Copy, or Report results.
  - **Dedicated About Page**: Immersive storytelling page.

### 2. Backend (API)
- **Tech**: Python, Flask.
- **Location**: `api_server.py`
- **Features**:
  - **Hybrid Search**: Combines Vector Search (ChromaDB) + Keyword Search (BM25).
  - **LLM Integration**: Connects to local Ollama instances (ALLaM, Qwen).
  - **Feedback Loop**: Stores user interactions in SQLite (`feedback.db`) for future fine-tuning.

### 3. AI & Data
- **LLMs**: `iKhalid/ALLaM:7b` (Saudi) and `qwen3:8b` (Alibaba).
- **Embeddings**: `BAAI/bge-m3` for state-of-the-art Arabic semantic understanding.
- **Dataset**: 1.4M+ verses from the `AraPoems_Dataset.csv`.

---

## 🎯 Problem & Solution

### The Challenge
Searching for Arabic poetry is difficult because:
1.  **Semantic Gap**: Traditional search fails if you don't know the exact words (e.g., searching for "sadness" won't find poems that express grief without using the word "sad").
2.  **Morphology**: Arabic is complex; a single root word has many forms, confusing standard keyword search.
3.  **Privacy & Cost**: Using cloud APIs (like OpenAI) for millions of poems is expensive and exposes private data.

### The Solution: Hybrid RAG (Retrieval-Augmented Generation)
We solved this by building a **Local RAG System**:
1.  **Hybrid Search**: We combine **Vector Search** (for meaning) with **BM25** (for keywords) to get the best of both worlds.
2.  **Local Intelligence**: We use **Ollama** to run powerful open-source models (ALLaM, Qwen) locally on your GPU, ensuring privacy and zero cost.
3.  **Agentic Workflow**: The system doesn't just search; it "thinks" about your query to extract metadata (Poet, Era, Emotion) before searching.

---

## 📖 The Story

It started with a simple frustration. I love Arabic poetry, but I found myself constantly struggling to find specific verses. I would remember a feeling, a metaphor, or a fragmented line, but traditional search engines failed me. They needed exact keywords, but poetry is about *meaning*, not just words.

I realized that if I could teach a machine to understand the "soul" of the poem—the sadness in a eulogy, the pride in a battle hymn—I could unlock the entire history of Arabic literature.

That's when the idea hit me: **Why not use AI?**

I didn't just want a chatbot that hallucinates; I wanted a grounded, accurate search engine that uses AI to *understand* my query and then retrieves the *real* text from a trusted database. This journey led me to explore RAG, Vector Databases, and Local LLMs, turning a personal annoyance into a cutting-edge technical solution.

---

## 🎓 Learning Journey & Goals

This project serves as a practical masterclass in modern AI engineering, covering:

### 1. RAG (Retrieval-Augmented Generation)
- **Goal**: Learn how to connect an LLM to a private dataset.
- **Implementation**: We built a pipeline that retrieves relevant poems from a CSV and feeds them to the LLM to generate an answer.

### 2. Local LLMs & Inference
- **Goal**: Understand how to run and optimize AI models on consumer hardware.
- **Implementation**: We integrated **Ollama** to run quantized models (7B/8B parameters) efficiently, avoiding cloud dependency.

### 3. Vector Databases & Embeddings
- **Goal**: Learn how machines "understand" meaning.
- **Implementation**: We used **ChromaDB** and **BGE-M3** embeddings to convert poetic verses into mathematical vectors for semantic search.

### 4. Full-Stack AI Integration
- **Goal**: Bridge the gap between Python AI scripts and modern Web UIs.
- **Implementation**: We built a **Flask API** to serve the AI logic and a **React Frontend** to provide a polished user experience.

---

## 🚀 How to Run (Development)

You need **two terminal windows** open to run the full stack.

### Terminal 1: Backend
```bash
# Activate your virtual environment if you have one
python api_server.py
```
*Runs on `http://localhost:8000`*

### Terminal 2: Frontend
```bash
cd "ui(poem-finder)"
npm run dev
```
*Runs on `http://localhost:5173`*

---

## 🌟 Key Features

1.  **Semantic Search**: Understands "sad poem about loss" and finds relevant verses even if they don't contain those exact words.
2.  **Raw LLM Answer**: Provides a direct, conversational answer from the AI model alongside the search results.
3.  **Feedback Loop**:
    - **Explicit**: "Like" and "Best Result" buttons.
    - **Implicit**: Tracking "Copy" actions.
    - **Negative**: "All Bad" modal for detailed user feedback.
4.  **Model Selector**: Switch between **ALLaM** (Specialized in Arabic culture) and **Qwen** (Strong logic) on the fly.

---

## 📂 Key Files & Structure

### Backend
- **`api_server.py`**: The Flask API entry point.
- **`query_parser.py`**: The "Brain". Uses LLM to extract metadata (Poet, Era, Emotion) from queries.
- **`hybrid_search.py`**: The "Engine". Orchestrates Vector + Keyword search.
- **`feedback_manager.py`**: Manages the SQLite database for user feedback.
- **`data_manager.py`**: Efficiently loads the massive CSV dataset using Polars.

### Frontend (`ui(poem-finder)/`)
- **`App.tsx`**: Main application logic and routing.
- **`services/geminiService.ts`**: API client for communicating with the backend.
- **`components/`**:
  - **`PoemCard.tsx`**: Displays individual poems with metadata.
  - **`AboutPage.tsx`**: The "About Us" page.
  - **`RawAnswerCard.tsx`**: Displays the direct LLM response.

---

## 🌍 Deployment

- **Local Sharing**: See `LOCAL_DEPLOYMENT_GUIDE.md` for sharing via Ngrok.
- **Production**: See `DEPLOYMENT_CHECKLIST.md` for Docker and Cloud setup.
