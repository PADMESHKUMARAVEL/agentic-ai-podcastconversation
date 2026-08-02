# Lenny Growth Assistant

> An AI-powered conversational assistant grounded in Lenny's Podcast transcripts — featuring RAG, multi-session chat, Ship30for30 essay generation, and a live Artifact Viewer.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend                        │
│   Sidebar │ ChatPanel │ ArtifactViewer │ ModelSelector  │
└─────────────────────────┬───────────────────────────────┘
                          │ HTTP/SSE
┌─────────────────────────▼───────────────────────────────┐
│                   FastAPI Backend                        │
│  /chat  /sessions  /session/{id}  /config/model         │
│                                                          │
│  ┌──────────────┐  ┌───────────────────────────────┐    │
│  │ Intent Router│  │         Orchestrator           │    │
│  └──────┬───────┘  └──────────────┬────────────────┘    │
│         │                         │                      │
│  ┌──────▼──────────────────────┐  │                      │
│  │         Skills              │  │                      │
│  │  QA │ Ship30 │ Artifact     │◄─┘                      │
│  └──────┬──────────────────────┘                         │
│         │                                                │
│  ┌──────▼──────┐  ┌─────────────┐  ┌────────────────┐   │
│  │ LLM Factory │  │  RAG/FAISS  │  │  PostgreSQL DB  │   │
│  │  Ollama     │  │  Retriever  │  │  Sessions       │   │
│  │  OpenAI     │  │  Embeddings │  │  Messages       │   │
│  │  Anthropic  │  │  Transcripts│  │  Artifacts      │   │
│  └─────────────┘  └─────────────┘  └────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites

| Tool | Version |
|---|---|
| Python | 3.12+ |
| Node.js | 20+ |
| Docker | 24+ (for PostgreSQL) |
| Ollama | Latest |

### 1. Clone and set up the workspace

```bash
git clone <repo-url> lenny-growth-assistant
cd lenny-growth-assistant
```

### 2. Start PostgreSQL

```bash
docker compose up -d
```

### 3. Backend setup

```bash
cd backend

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your values (DATABASE_URL, MODEL_PROVIDER, etc.)
```

### 4. Run database migrations

```bash
alembic upgrade head
```

### 5. Download and index Lenny transcripts

```bash
# Downloads transcripts from GitHub and builds the FAISS index
python -m scripts.build_index
```

> The index build takes 2–5 minutes on first run (downloads models if needed).  
> The generated index is saved to `backend/data/faiss_index/` for instant reuse.

### 6. Start the backend

```bash
uvicorn app.main:app --reload --port 8000
```

### 7. Frontend setup

```bash
cd ../frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://lenny:lenny_secret@localhost:5432/lenny_db` | PostgreSQL connection string |
| `MODEL_PROVIDER` | `ollama` | LLM provider: `ollama` \| `openai` \| `anthropic` |
| `MODEL_NAME` | `llama3.2:3b` | Model name (provider-specific) |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OPENAI_API_KEY` | — | Required when `MODEL_PROVIDER=openai` |
| `ANTHROPIC_API_KEY` | — | Required when `MODEL_PROVIDER=anthropic` |
| `EMBEDDING_PROVIDER` | `sentence_transformers` | Embedding backend |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Embedding model name |
| `FAISS_INDEX_PATH` | `data/faiss_index` | Path to FAISS index directory |
| `TRANSCRIPTS_PATH` | `data/transcripts` | Path to raw transcript files |

---

## Ollama Setup

```bash
# Install Ollama (https://ollama.ai)
ollama pull llama3.2:3b

# Verify it's running
ollama list
curl http://localhost:11434/api/tags
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/chat` | Send message, receive SSE-streamed response |
| `POST` | `/new-session` | Create a new chat session |
| `GET` | `/sessions` | List all sessions |
| `GET` | `/session/{id}` | Get session with full message history |
| `POST` | `/config/model` | Switch LLM provider/model at runtime |
| `GET` | `/health` | Health check |

### Chat request example

```json
POST /chat
{
  "session_id": "uuid",
  "message": "What does Lenny say about finding product-market fit?"
}
```

### Artifact response example

```json
{
  "session_id": "uuid",
  "message_id": "uuid",
  "intent": "artifact_generation",
  "response": "Here is your landing page...",
  "artifact": {
    "type": "html",
    "content": "<!DOCTYPE html>..."
  }
}
```

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## Project Structure

```
agenticai-project/
├── docker-compose.yml          # Local PostgreSQL
├── .gitignore
├── README.md
├── design.md                   # UI/UX decisions
├── PRD.md                      # Product requirements
│
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   │   └── versions/
│   ├── data/
│   │   ├── transcripts/        # Raw Lenny transcripts (.txt)
│   │   └── faiss_index/        # Generated FAISS index (gitignored)
│   ├── scripts/
│   │   └── build_index.py      # Index build script
│   ├── tests/
│   └── app/
│       ├── main.py
│       ├── config/settings.py
│       ├── api/
│       ├── agents/orchestrator.py
│       ├── router/intent_router.py
│       ├── skills/
│       ├── llm/
│       ├── rag/
│       ├── services/
│       ├── database/
│       ├── models/
│       ├── schemas/
│       └── utils/
│
└── frontend/
    ├── package.json
    ├── vite.config.ts
    ├── tailwind.config.ts
    └── src/
        ├── pages/
        ├── components/
        ├── hooks/
        ├── services/
        └── types/
```
"# agentic-ai-podcastconversation" 
