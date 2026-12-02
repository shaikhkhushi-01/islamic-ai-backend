# Architecture and request lifecycle

## System overview

```text
User
 |
 v
Static frontend (HTML / CSS / JavaScript)
 |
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
   |-- Quran / Hadith retrieval integrations
   |-- SQLite knowledge lookup and RAG
   |-- Groq completion
   '-- history, feedback and admin operations
       |
       +--> SQLite database
       '--> Groq API
```

The diagram is a logical view of the repository. The service modules own business logic; route modules expose HTTP contracts.

## Application bootstrap

`main.py` constructs the FastAPI application, configures CORS, registers routers and runs database initialization plus seed-data setup at startup. The root and `/health` routes provide simple status responses.

## Request lifecycle: chat

1. The frontend submits a message to `POST /chat` and includes `Authorization: Bearer <token>`.
2. `routes/chat_routes.py` uses `get_current_user` to authenticate the request.
3. Empty messages receive a friendly prompt; exact greeting strings are handled directly.
4. Other messages are passed to `services.chat_service.process_chat`.
5. The chat service coordinates retrieval and generation. Quran/Hadith-specific engines and knowledge-base retrieval are separate source paths.
6. `rag_engine.py` reads knowledge rows from SQLite, selects detailed content when available, splits text into 700-character chunks and ranks each chunk.
7. The ranking score combines query-token overlap (65%) with RapidFuzz token-set similarity (35%). The top three positive matches are returned.
8. The Groq client in `ai_engine.py` calls `llama-3.3-70b-versatile` when generation is required.
9. The service returns the response payload; the chat/history service layer is responsible for persistence and associated metadata.

### Retrieval score

For a query Q and chunk C:

- Normalize both strings to lowercase alphanumeric/whitespace text.
- Compute query-token coverage: intersection size divided by number of unique query tokens, multiplied by 100.
- Compute RapidFuzz `token_set_ratio(Q, C)`.
- Combine: `0.65 × token_overlap + 0.35 × fuzzy_similarity`.

This is a lexical similarity heuristic. It is not a learned embedding similarity and is not a relevance probability.

## Authentication lifecycle

- Registration is exposed by `POST /register`.
- Login is exposed by `POST /login` and accepts OAuth2 form fields; the email is supplied in the `username` field.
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
| `feedback` | User rating and the associated question/answer |

The schema currently declares IDs and uniqueness constraints, but not explicit foreign-key constraints. Do not assume referential integrity is enforced by SQLite for these relationships.

## Module responsibilities

| Module | Responsibility |
|---|---|
| `main.py` | App creation, CORS, router registration and startup |
| `config.py` | Load and validate environment configuration |
| `database.py` | Database path, schema initialization, password hashing |
| `auth.py` | JWT issue/validation and role dependencies |
| `ai_engine.py` | Groq client, greeting and simple intent/emotion helpers |
| `rag_engine.py` | Chunking and lexical/fuzzy knowledge ranking |
| `routes/` | HTTP validation, dependency injection and response contracts |
| `services/` | Business logic, persistence and external source integrations |
| `models/` | Pydantic data models |

## Design boundaries

- Routes should remain thin: parse input, enforce dependencies, call a service, return a response.
- Services should own orchestration and persistence decisions.
- Database access should be parameterized; do not interpolate user input into SQL.
- External API failures should be handled at service boundaries and should not expose credentials or stack traces to users.
- Retrieval, generation, and source attribution should remain distinguishable so that future evaluation can measure them independently.
