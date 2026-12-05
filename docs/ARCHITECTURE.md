# Architecture and request lifecycle

## System overview

```text
User
 |
 v
Static frontend (HTML / CSS / JavaScript)
 | HTTPS + bearer token
 v
FastAPI application (main.py)
 |-- CORS middleware
 |-- Authentication routes
 |-- Chat routes
 |-- History routes
 |-- Feedback routes
 '-- Admin routes
       |
       v
   Service layer
   |-- authentication and JWT-backed user lookup
   |-- chat orchestration
   |-- Quran / Hadith local-corpus lookup
   |-- SQLite knowledge lookup and lightweight RAG
   |-- Groq completion
   '-- history, feedback and admin operations
       |
       +--> SQLite database
       +--> Local Quran/Hadith JSON files
       '--> Groq API
```

This is a logical view of the repository, not a claim of independently deployed microservices. The application is a modular monolith: one FastAPI process with route, service and data-access modules.

## Bootstrap

`main.py` constructs the FastAPI application, configures CORS, registers routers and runs database initialization plus seed-data setup at startup. The root and `/health` routes provide basic process-level status. A healthy response from `/health` does not prove that SQLite writes, authentication, the Groq provider or chat generation are healthy.

## Chat request lifecycle

1. The frontend submits a message to `POST /chat` and includes `Authorization: Bearer <token>`.
2. The chat route authenticates the user through `get_current_user`.
3. The chat service handles greetings and coordinates Quran/Hadith lookup and knowledge-base retrieval.
4. The RAG engine reads knowledge rows from SQLite, selects detailed content when available, splits text into fixed 700-character chunks and ranks each chunk.
5. The current chunk score combines query-token coverage (65%) with RapidFuzz token-set similarity (35%).
6. The service builds a context-constrained prompt and calls the configured Groq chat-completions model when generation is required.
7. The response and source metadata are returned; the service persists the user's chat record.

### Current retrieval score

For query Q and chunk C:

- Normalize both strings to lowercase alphanumeric/whitespace text.
- Compute query-token coverage: intersection size divided by number of unique query tokens, multiplied by 100.
- Compute RapidFuzz `token_set_ratio(Q, C)`.
- Combine: `0.65 × token_overlap + 0.35 × fuzzy_similarity`.

This is a lexical similarity heuristic. The current implementation returns the top three positive matches; it does not use a learned embedding model, a vector database, or a trained reranker. A positive score alone is not evidence that a chunk is relevant.

## LLM configuration

- Provider: Groq API.
- Model: `GROQ_MODEL` environment variable.
- Default: `openai/gpt-oss-120b`.
- API key: `GROQ_API_KEY`, loaded from deployment environment/local `.env`.

Model availability is account- and provider-dependent. A configured model string is not proof that the live API key can access it; a real provider request is required to verify access. Never commit or expose the API key.

## Quran and Hadith lookup

The Quran and Hadith modules load local JSON datasets and use RapidFuzz partial-string matching against selected text/topic fields. This is a local fuzzy search feature, not a source-authentication system. The returned data must be reviewed against a trusted edition/corpus before being treated as scholarly evidence. Dataset provenance, translation/edition, licensing and coverage should be documented before academic claims are made.

## Authentication lifecycle

- Registration is exposed by `POST /register`.
- Login is exposed by `POST /login` and accepts OAuth2 form fields; email is supplied in the `username` field.
- A successful login returns a bearer access token.
- Protected routes resolve the token through `auth.get_current_user`.
- Admin routes additionally use `require_admin` to enforce the stored role.

## Data layer

SQLite schema creation lives in `database.py`. Current tables include:

| Table | Purpose |
|---|---|
| `users` | Username, email, password hash and role |
| `knowledge` | Topic content, type, detailed content and reference |
| `chat_history` | User question/answer, intent and timestamp |
| `chat_memory` | Session/topic memory records |
| `feedback` | User rating and associated question/answer |

Inspect the actual schema before designing migrations or claiming referential integrity.

## Module responsibilities

| Module | Responsibility |
|---|---|
| `main.py` | App creation, CORS, router registration and startup |
| `config.py` | Load and validate environment configuration |
| `database.py` | Database path, schema initialization, password hashing |
| `auth.py` | JWT issue/validation and role dependencies |
| `ai_engine.py` | Groq client, configurable model and greeting helpers |
| `rag_engine.py` | Chunking and lexical/fuzzy knowledge ranking |
| `routes/` | HTTP validation, dependency injection and response contracts |
| `services/` | Business logic, persistence and external-source orchestration |
| `models/` | Pydantic data models |

## Research-grade next steps (not yet implemented)

1. Version and document the Quran/Hadith corpora, including provenance, edition/translation, identifiers and licensing.
2. Replace fixed-character chunking with source-aware, paragraph/ayah/hadith-aware chunk records.
3. Add a labelled, human-reviewed query set with expected source IDs and abstention labels.
4. Compare the current lexical baseline against BM25 and embedding retrieval on a held-out split.
5. Evaluate Recall@k, MRR/nDCG, citation validity, answer faithfulness, abstention quality and latency separately.
6. Add API integration and end-to-end tests, including user isolation and provider-failure behaviour.
7. Publish measured results, model/version details, evaluation dates and limitations.

Do not describe these proposed extensions as existing capabilities.
