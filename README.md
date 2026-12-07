# Islamic AI Assistant

An Islamic question-answering web application with a static HTML/CSS/JavaScript frontend, a FastAPI backend, SQLite-backed user/knowledge data, Quran and Hadith lookup modules, and Groq-hosted language-model generation.

> **Research transparency:** The current knowledge retrieval is a lightweight lexical/fuzzy baseline (token overlap + RapidFuzz), not embedding-based semantic search. The UI confidence-style value is heuristic, not a calibrated probability. The Quran/Hadith lookup modules use local JSON corpora and fuzzy text matching; their results require source-level scholarly verification.

## System at a glance

- **Frontend:** HTML, CSS, vanilla JavaScript
- **Backend:** Python, FastAPI
- **LLM provider:** Groq API
- **Default model:** `openai/gpt-oss-120b` (override with `GROQ_MODEL`)
- **Data:** SQLite (production must use a persistent disk; see deployment note below)
- **Knowledge retrieval:** fixed-size chunks, token overlap and RapidFuzz token-set similarity
- **Quran/Hadith lookup:** local JSON datasets + fuzzy matching
- **Authentication:** password hashing, JWT bearer tokens, role-protected admin routes
- **Hosting:** Vercel frontend, Render backend

## Live application

- Frontend: https://islamic-ai-frontend.vercel.app/
- Admin page: https://islamic-ai-frontend.vercel.app/admin.html
- Backend health: https://islamic-ai-backend-b4z6.onrender.com/health

Production availability and live model access must be verified independently; a successful GitHub build does not prove that the Render service or external Groq API is healthy.


## Production database persistence (important)

The default SQLite file is stored beside the application code and may be lost when a hosting platform replaces an instance. On Render, attach a persistent disk to the backend service (mount path `/var/data`) and set the environment variable:

```env
DATABASE_PATH=/var/data/islamic_ai.db
```

Then redeploy the backend. Keep the same disk attached to the same service; do not delete or recreate it during routine deploys. Existing accounts in an ephemeral SQLite file are not automatically migrated to the persistent disk. If the service already has accounts that must be retained, back up/export its current database before switching paths and migrate it to the mounted disk. Without this Render dashboard disk + environment configuration, code changes alone cannot guarantee accounts survive restarts/redeploys.

## Request lifecycle

1. The browser sends a signed-in user's message to `POST /chat` with a bearer token.
2. FastAPI authenticates the user and validates the request.
3. The chat service handles greetings and coordinates Quran/Hadith and knowledge-base retrieval.
4. The lightweight RAG engine ranks SQLite knowledge chunks using lexical overlap and fuzzy similarity.
5. When sufficient context is available, the prompt service sends the question and retrieved context to Groq.
6. The response and metadata are returned to the frontend; user chat history is persisted by the service layer.

See [Architecture](docs/ARCHITECTURE.md) for the current implementation details.

## Repository map

```text
.
├── main.py                 # FastAPI app, middleware, routers, startup
├── config.py               # Environment-backed configuration
├── database.py             # SQLite schema and password hashing
├── auth.py                 # JWT and authenticated-user dependencies
├── ai_engine.py            # Groq client, model selection and greeting helpers
├── rag_engine.py           # Chunking and lexical/fuzzy ranking
├── routes/                 # HTTP endpoints
├── services/               # Business logic and integrations
├── models/                 # Pydantic request/response models
├── tests/                  # Deterministic unit tests
└── docs/                   # Architecture, API, setup, limitations
```

## Local setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

Create a local `.env` file (never commit it):

```env
SECRET_KEY=<long-random-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=<your-groq-api-key>
# Optional: override the default model only if enabled for your Groq account.
GROQ_MODEL=openai/gpt-oss-120b
# Optional first-admin bootstrap; only used if the account does not exist.
ADMIN_EMAIL=
ADMIN_USERNAME=
ADMIN_PASSWORD=
```

Production secrets belong in Render environment settings, not source control. Do not share API keys or JWT secrets in chat, issues, screenshots, or commits.

Start the API:

```bash
uvicorn main:app --reload
```

- Health: `http://127.0.0.1:8000/health`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

Run deterministic unit tests:

```bash
python -m unittest discover -s tests -v
```

The frontend is static HTML/CSS/JavaScript. Serve its directory with a static server and configure its API base URL for the local backend during development.

## Technical documentation

- [Architecture and request lifecycle](docs/ARCHITECTURE.md)
- [API reference](docs/API.md)
- [Developer guide](docs/DEVELOPMENT.md)
- [Security, limitations and evaluation plan](docs/QUALITY_AND_LIMITATIONS.md)
- [MBZUAI research brief](docs/MBZUAI_RESEARCH_BRIEF.md)
- [Reproducible evaluation protocol](docs/MBZUAI_EVALUATION_PROTOCOL.md)

## Research and responsible-use boundaries

- Current knowledge retrieval is lexical/fuzzy, not vector-embedding retrieval.
- The current Quran/Hadith matching logic is fuzzy lookup over local JSON files, not a complete authenticated scholarly citation pipeline.
- Confidence values are heuristic and must not be interpreted as answer probabilities.
- The project does not yet claim benchmark accuracy, citation precision, hallucination rate, multilingual quality or latency improvements.
- Islamic answers can depend on context and scholarly tradition. The assistant is an educational aid, not a replacement for qualified scholars.

## Engineering principles

Preserve API contracts, keep secrets out of Git, test changes to authentication/retrieval/persistence, and document implemented capabilities separately from proposed research extensions. Add a license before redistributing the project under an open-source license.
