# Product Requirements Document (PRD) — Lenny Growth Assistant

**Version:** 1.0.0  
**Date:** 2026-07  
**Status:** In Development  

---

## 1. Problem Statement

Lenny Rachitsky's podcast contains over 400 episodes with world-class product and growth advice. This knowledge is locked inside hour-long audio files and dense transcripts. Users who want specific insights must either listen to entire episodes or rely on imperfect search.

There is no tool that:
- Lets you have a **conversation** with the entire Lenny catalogue
- Generates structured long-form content (essays) grounded in real episodes
- Produces polished HTML/Markdown artifacts from that knowledge

---

## 2. Goals

1. **G1**: Enable precise, grounded Q&A over all Lenny transcripts without hallucination
2. **G2**: Generate Ship30for30-quality essays (~1250 words) on demand using Lenny's insights as source material
3. **G3**: Produce ready-to-use HTML and Markdown artifacts (landing pages, frameworks, posts)
4. **G4**: Persist all conversations across browser sessions with full history recall
5. **G5**: Support local Ollama execution for offline/private use, and cloud models for high quality
6. **G6**: Provide a ChatGPT-calibre UX with real-time token streaming

---

## 3. Users

### Primary User: Product Manager / Growth Professional

- Consumes Lenny's content regularly
- Needs actionable frameworks quickly
- Values source attribution and accuracy
- May work offline or in bandwidth-constrained environments

### Secondary User: Developer / AI Engineer

- Evaluating agentic RAG architectures
- Wants to see clean code structure and swap LLM providers
- Interested in the artifact generation pattern

---

## 4. Non-Goals (v1.0)

- User authentication or multi-user accounts
- Audio/video ingestion (transcripts only)
- Real-time web search augmentation
- Mobile native apps

---

## 5. Features

### F1 — Multi-Session Chat

- Create unlimited named chat sessions
- Sessions persist in PostgreSQL
- Full message history visible on session recall
- Sessions listed in sidebar sorted by recency

### F2 — Retrieval-Augmented Generation (RAG)

- All Lenny transcripts chunked and indexed in FAISS
- Top-k semantic chunks retrieved per query
- Answers grounded in retrieved context only
- Source episode cited in response (episode title + timestamp when available)
- FAISS index rebuilt by running `python -m scripts.build_index`

### F3 — Intent Routing

Automatically classifies each message into one of four intents:

| Intent | Trigger examples |
|---|---|
| `question_answer` | "What does Lenny say about...", "How does X work?" |
| `ship30` | "Write an essay about...", "Generate a 1250 word post..." |
| `artifact_generation` | "Create an HTML page for...", "Generate a markdown template" |
| `general_chat` | "Hello", "Thanks", casual conversation |

### F4 — Q&A Skill

- Retrieves top-5 semantically similar chunks
- Builds a grounded answer using retrieved context
- Returns citations: episode title and chunk source
- If no relevant chunks found: says "I don't have information on this from Lenny's transcripts"

### F5 — Ship30for30 Essay Skill

Output format:
- **Hook**: Bold, attention-grabbing opening line
- **Body**: 4–6 sections with bold headers and bullet points
- **Takeaway**: Single clear actionable conclusion
- Word count: ~1250 words
- Format: Rendered Markdown in chat + available as Markdown artifact

### F6 — Artifact Generation Skill

Two output types:

**Markdown Artifact**
```json
{ "type": "markdown", "content": "# Title\n..." }
```

**HTML Artifact**
```json
{ "type": "html", "content": "<!DOCTYPE html>..." }
```

Artifacts are:
1. Persisted in the `artifacts` table linked to the generating message
2. Displayed in the Artifact Viewer panel
3. Viewable in Preview or Source mode

### F7 — Artifact Viewer

- Opens alongside chat when an artifact is generated
- Preview tab: iframe (HTML) or react-markdown (Markdown)
- Source tab: Monaco Editor (read-only) with Copy button
- iframe sandboxed with `allow-scripts` only

### F8 — LLM Provider Switching

- Change `MODEL_PROVIDER` in `.env` to switch globally
- Or call `POST /config/model` to switch at runtime without restart
- No business logic directly imports provider SDKs — all through `BaseLLM` interface

### F9 — SSE Streaming

- `POST /chat` returns `text/event-stream`
- Tokens streamed as `data: <token>\n\n`
- Frontend renders tokens progressively with a blinking cursor
- Fallback to non-streaming HTTP if provider doesn't support it

---

## 6. Architecture

### Backend (Python / FastAPI)

```
FastAPI
  └── Orchestrator (agents/orchestrator.py)
        ├── Intent Router  →  question_answer / ship30 / artifact_generation / general_chat
        ├── Q&A Skill      →  RAG Retriever + LLM
        ├── Ship30 Skill   →  RAG Retriever + LLM (long-form prompt)
        └── Artifact Skill →  LLM (structured output)
              └── LLM Factory  →  OllamaProvider | OpenAIProvider | ClaudeProvider
              └── RAG Pipeline →  Loader → Chunker → Embedder → FAISS → Retriever
              └── Database     →  SQLAlchemy async + PostgreSQL
```

### Frontend (React / Vite / TypeScript)

```
App
  ├── Sidebar (sessions + new chat + model selector)
  ├── ChatPage
  │     ├── ChatPanel (message list + input)
  │     │     └── MessageBubble (user/assistant/system)
  │     └── ArtifactViewer (preview/source tabs)
  └── Services (Axios + SSE client)
```

---

## 7. Data Model

### sessions
| Column | Type | Notes |
|---|---|---|
| id | UUID | Primary key |
| title | VARCHAR(255) | First 40 chars of first message |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### messages
| Column | Type | Notes |
|---|---|---|
| id | UUID | Primary key |
| session_id | UUID | FK → sessions |
| role | VARCHAR(20) | `user` \| `assistant` \| `system` |
| content | TEXT | Message body |
| intent | VARCHAR(50) | Classified intent |
| created_at | TIMESTAMP | |

### artifacts
| Column | Type | Notes |
|---|---|---|
| id | UUID | Primary key |
| message_id | UUID | FK → messages |
| type | VARCHAR(20) | `html` \| `markdown` |
| content | TEXT | Full artifact content |
| created_at | TIMESTAMP | |

---

## 8. Milestones

| Milestone | Target | Description |
|---|---|---|
| M1 | Day 1 | Monorepo skeleton, config, docs |
| M2 | Day 2 | DB layer + migrations live |
| M3 | Day 3 | LLM abstraction + Ollama working |
| M4 | Day 4 | FAISS index built from real transcripts |
| M5 | Day 5 | Agent router + all 3 skills functional |
| M6 | Day 6 | FastAPI endpoints + SSE streaming |
| M7 | Day 7 | React frontend complete with Artifact Viewer |
| M8 | Day 8 | Integration testing + polish |

---

## 9. Acceptance Criteria

| # | Criterion |
|---|---|
| AC1 | User can create a new session and ask a question; receives a grounded answer citing a Lenny episode |
| AC2 | User can switch sessions; previous messages reload correctly |
| AC3 | Requesting a Ship30 essay produces ≥ 1000 words with bold headers and bullet points |
| AC4 | Requesting "generate an HTML landing page" opens the Artifact Viewer with a working iframe preview |
| AC5 | Setting `MODEL_PROVIDER=openai` in `.env` and restarting uses OpenAI without code changes |
| AC6 | Calling `POST /config/model` hot-swaps the model without restart |
| AC7 | Tokens stream progressively in the chat panel (SSE) |
| AC8 | All API endpoints return correct HTTP status codes and JSON error bodies on failure |
| AC9 | `alembic upgrade head` + `python -m scripts.build_index` + `uvicorn app.main:app` runs without errors on fresh clone |
| AC10 | Frontend is responsive and usable on mobile (≥ 375px width) |

---

## 10. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Ollama model too slow for streaming | Medium | Medium | Use `llama3.2:3b` (fastest), expose timeout config |
| FAISS index size > available RAM | Low | High | Limit chunk count; use IVF index for large corpora |
| Transcript copyright issues | Low | Medium | Use transcripts from public GitHub repo; no redistribution |
| OpenAI/Anthropic rate limits | Low | Low | Implement retry with exponential backoff |
| PostgreSQL container restart data loss | Low | High | Named Docker volume (`postgres_data`) persists across restarts |
