# Islamic AI Assistant

A full-stack Islamic question-answering application combining Quran and Hadith retrieval, a lightweight knowledge-base retrieval pipeline, and Groq-hosted language-model responses.

> **Implementation note:** The knowledge RAG path uses lexical overlap and fuzzy matching; it is not an embedding/vector-database implementation. The confidence-style UI score is heuristic, not a calibrated probability.

## At a glance

- **Frontend:** HTML, CSS, vanilla JavaScript
- **Backend:** Python, FastAPI
- **Language model:** Groq API — `llama-3.3-70b-versatile`
- **Knowledge store:** SQLite
- **Knowledge retrieval:** token overlap + RapidFuzz token-set similarity
- **Authentication:** OAuth2 password form + JWT bearer tokens
- **Deployment:** Vercel frontend, Render backend

## Live application

- Frontend: https://islamic-ai-frontend.vercel.app/
- Admin page: https://islamic-ai-frontend.vercel.app/admin.html
- Backend health: https://islamic-ai-backend-b4z6.onrender.com/health

## Chat request lifecycle

1. The browser sends a signed-in user's message to `POST /chat` with a bearer token.
2. FastAPI validates the token and passes the request to the chat route.
3. Greeting handling is applied where relevant.
4. The chat service coordinates Quran/Hadith lookup and knowledge retrieval paths.
5. The lightweight RAG engine ranks SQLite knowledge chunks using lexical overlap and fuzzy similarity.
6. Retrieved context and instructions are passed to the Groq model when generation is needed.
7. The response is returned to the frontend; chat history is handled by the service layer.

See [Architecture](docs/ARCHITECTURE.md) for the detailed flow.

## Repository map

```text
.
├── main.py                 # FastAPI app, middleware, routers, startup
├── config.py               # Environment-backed configuration
├── database.py             # SQLite schema and password hashing
├── auth.py                 # JWT and authenticated-user dependencies
├── ai_engine.py            # Greeting helpers and Groq client
├── rag_engine.py           # Chunking and lexical/fuzzy ranking
├── routes/                 # HTTP endpoints
├── services/               # Business logic and integrations
├── models/                 # Pydantic request/response models
├── tests/                  # Deterministic unit tests
└── docs/                   # Architecture, API, setup, limitations
```

Some modules intentionally remain at the repository root to match the current imports.

## Run locally

### 1. Create an environment

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a local `.env` file (never commit it):

```env
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=your-groq-api-key
# Optional initial-admin bootstrap; only used if the account does not exist.
ADMIN_EMAIL=
ADMIN_USERNAME=
ADMIN_PASSWORD=
```

Production secrets belong in Render environment settings, not source control. Existing admin credentials are not reset during startup.

### 3. Start the API

```bash
uvicorn main:app --reload
```

- Health: `http://127.0.0.1:8000/health`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

### 4. Run deterministic unit tests

```bash
python -m unittest discover -s tests -v
```

Tests use temporary SQLite databases. They do not modify the deployed database or call the Groq API.

The frontend is static HTML/CSS/JavaScript. Serve its directory with a static server and configure its API base URL for your local backend when developing locally.

## Technical documentation

- [Architecture and request lifecycle](docs/ARCHITECTURE.md)
- [API reference](docs/API.md)
- [Developer guide](docs/DEVELOPMENT.md)
- [Security, limitations and evaluation plan](docs/QUALITY_AND_LIMITATIONS.md)

## Limitations and responsible use

- The current knowledge retrieval implementation is lexical/fuzzy matching, not embedding-based semantic search.
- The displayed confidence-style score is heuristic and is not proof of correctness.
- Citation extraction/validation is not a complete scholarly source-verification system.
- The assistant is an educational aid, not a substitute for qualified scholars or professional advice.
- No accuracy, faithfulness, citation-precision, hallucination-rate, multilingual-quality or latency claim is made without a labelled evaluation set and repeatable measurements.

## Development principles

Preserve API contracts, keep secrets out of Git, test changes to authentication/retrieval/persistence, and document capabilities accurately. Add a license file before redistributing under an open-source license.
