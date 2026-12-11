# NoteMind AI : AI Study Lab & Multi-Persona Tutor 🧠✨
> **Next-Generation Autonomous Student Study Lab & Multi-Persona AI Tutor**

[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://python.org/)
[![ChromaDB](https://img.shields.io/badge/Vector_DB-ChromaDB-FF6600)](https://www.trychroma.com/)
[![Gemini](https://img.shields.io/badge/LLM_Inference-Google_Gemini-4285F4?logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![OpenRouter](https://img.shields.io/badge/Fallback-OpenRouter-7C3AED)](https://openrouter.ai/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

NoteMind AI is a state-of-the-art AI-powered study companion. It transforms dense textbooks, PDFs, and YouTube lecture transcripts into active-recall flashcards, self-grading quizzes, structured executive cheat sheets, and adaptive AI tutor conversations across four pedagogical personas.

---

## 🌟 Key Features

### 1. 🎓 Multi-Persona AI Tutor (`/ask`)
Engage in contextual, grounded study conversations with an AI tutor that adapts to your learning style:
- **Standard Tutor**: Crisp, structured explanations with real-world examples and step-by-step clarity.
- **ELI5 Mode (Explain Like I'm 5)**: Intuitive real-world analogies (cooking, sports, gaming) and friendly emojis.
- **Professor Mode**: Academic lecture-grade rigor with formal principles and mathematical derivations.
- **Exam Cram Coach**: High-speed, high-yield cramming: must-know definitions, formulas, top exam traps, and memorable mnemonics.
- **Voice Interactivity & Text-to-Speech**: Hands-free studying with live microphone voice recognition and spoken responses.

### 2. ⚡ 1-Click Executive Cheat Sheets (`/study-lab`)
Generate comprehensive cheat sheets for any uploaded material or topic:
- **Executive Overview**: High-level synthesis of what matters.
- **Core Concepts Matrix**: Terms tagged by importance (*Core*, *High*, *Advanced*).
- **Exam Traps & Pitfalls**: Common misconceptions tested on exams.
- **Mnemonics & Key Formulas**: High-yield memory frameworks.
- **Instant Markdown Export**: 1-click clipboard copy for Obsidian, Notion, or paper notes.

### 3. 🃏 Interactive 3D Study Lab & Self-Grading Quiz (`/study-lab`)
- **3D Flip Flashcards**: Active-recall cards with smooth 3D flip animation, category tagging, and mastery status tracking.
- **Interactive Quiz Engine**: Multiple-choice questions with instant correct/incorrect feedback, answer explanations, and live score tracking.

### 4. 📚 Multi-Source RAG Pipeline (`/materials`)
- Ingest documents from **PDF files**, **plain text / markdown**, and **YouTube video URLs** (with automatic transcript extraction via `yt-dlp`).
- Indexed into **ChromaDB** using dense semantic vector embeddings.
- Precise chunk-level citation grounding with document references.

### 5. 🚀 High-Availability Cloud Inference (Gemini Primary + OpenRouter Fallback)
- **Primary**: Powered by **Google Gemini** (`gemini-3.1-flash-lite` for fast, low-cost chat Q&A; `gemini-3.5-flash` / `gemini-flash-latest` for executive cheat sheets and quizzes).
- **Fallback**: Automatic **OpenRouter** API failover with multi-key rotation across free-tier models.
- **Semantic Embeddings**: Dense vector indexing using `sentence-transformers/all-MiniLM-L6-v2` with ChromaDB.

### 6. 🎨 Modern Clean Light Design
- Crisp, clean white aesthetic with subtle glassmorphic navigation headers.
- Built with Tailwind CSS and Lucide icons for maximum readability during late-night study sessions.

---

## 🏛️ Architecture

```mermaid
graph TD
    A[User Study Materials\nPDFs, YouTube, Text] -->|Ingest API| B(Backend FastAPI RAG Engine)
    B -->|Semantic Chunking| C(all-MiniLM-L6-v2 Embedder)
    C -->|Vector Indexing| D[(ChromaDB Vector Store)]
    
    E[Student Query / Persona] -->|Search| D
    D -->|Context Hits| F(Prompt Assembly)
    F -->|Primary Inference| G(Google Gemini Flash-Lite / Flash)
    G -->|Fallback Failover| H[OpenRouter Multi-Key Engine]
    G -->|Grounded Answer| I[Interactive Frontend UI]
    H -->|Grounded Answer| I
    
    I --> J[AI Tutor Chat]
    I --> K[Executive Cheat Sheet]
    I --> L[3D Flashcards & Quiz]
```

---

## 🚀 Quickstart Guide

### Prerequisites
- **Node.js** (v18 or higher)
- **Python** (v3.10 or higher)
- **Google Gemini API Key** (Get one at [aistudio.google.com](https://aistudio.google.com/apikey))
- **OpenRouter API Key** *(Optional fallback)* (Get free keys at [openrouter.ai](https://openrouter.ai/keys))

---

### 1. Clone the Repository
```bash
git clone https://github.com/saran-hash/NoteMind-AI.git
cd NoteMind-AI
```

---

### 2. Configure Environment Variables
Copy the example file at the project root and supply your Gemini API key (and optional OpenRouter fallback keys):

```bash
# Single root environment (Frontend + Backend)
cp .env.example .env
```

Edit `.env`:
```env
HOST=127.0.0.1
PORT=5000
GEMINI_API_KEY=your_gemini_api_key_here
# Optional OpenRouter fallback keys
open_router_key=your_optional_openrouter_key_here
open_router_key_2=your_optional_second_key_here
```

---

### 3. Start the Backend
```bash
# Set up virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Run the backend server
python -m uvicorn app:app --app-dir backend --host 127.0.0.1 --port 5000
```
The backend server starts at `http://127.0.0.1:5000`. Interactive Swagger docs are available at `http://127.0.0.1:5000/docs`.

---

### 4. Start the Frontend
In a new terminal window:
```bash
# Install dependencies
npm install

# Start development server
npm run dev
```
> Open **`http://localhost:8080`** in your browser!

---

FastAPI also provides an OpenAPI schema at `/openapi.json`.\n\n## 🔌 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | `GET` | Service health check and loaded model status. |
| `/api/ingest` | `POST` | Ingests PDFs, plain text, or YouTube lecture URLs into ChromaDB. |
| `/api/ask` | `POST` | RAG retrieval + persona-grounded tutor answer generation. |
| `/api/study/cheatsheet` | `POST` | Generates structured executive cheat sheets from study materials. |
| `/api/study/quiz` | `POST` | Generates active-recall flashcards and multiple-choice quizzes. |

---

## 🛠️ Technology Stack

- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Lucide React, Canvas Confetti.
- **Backend**: Python 3.11, FastAPI, Uvicorn, Pydantic.
- **Vector Database**: ChromaDB (dense semantic indexing).
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2` (semantic embeddings with fallback compatibility).
- **Document Extractors**: `pypdf`, `youtube-transcript-api`, `yt-dlp`.
- **LLM Inference**: Google Gemini API (Primary: Flash-Lite / Flash) with OpenRouter Cloud API fallback.

---

## 📄 License
This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## Standalone PDF RAG API (FastAPI + BGE-small)

A separate backend-only PDF question-answering API is available in [`backend/document_rag`](backend/document_rag/README.md). It uses **FastAPI**, **PyMuPDF**, **BAAI/bge-small-en-v1.5**, **ChromaDB**, and **Gemini**. It does not replace the existing NoteMind API or require a frontend.

### Quick start

1. Install the backend dependencies: `pip install -r backend/requirements.txt`.
2. Add `GEMINI_API_KEY` to the repository-root `.env` file (see `.env.example`).
3. Start it from the repository root: `python -m uvicorn backend.document_rag.main:app --host 127.0.0.1 --port 8001 --reload`.
4. Open `http://127.0.0.1:8001/docs` to upload PDFs and test chat endpoints.

See the [standalone PDF RAG guide](backend/document_rag/README.md) for endpoint examples, metadata filtering, and limitations. The BGE model is downloaded on first use; persistent ChromaDB data is kept out of Git.
