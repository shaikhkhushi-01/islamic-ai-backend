# System Design

## Goals
- Provide a simple interface for Islamic knowledge questions.
- Prefer direct Quran/Hadith lookup when those modules return records.
- Ground general answers in retrieved knowledge.
- Separate HTTP routes, chat orchestration, retrieval, persistence, and admin operations.
- Make limitations explicit.

## API surface
The application registers chat, authentication, admin, history, and feedback routers. Exact endpoint contracts should be taken from route definitions and the generated OpenAPI schema at /docs; this overview intentionally avoids guessing request fields.

## Chat orchestration
The chat service applies query rewriting, greeting handling, direct scripture searches, knowledge retrieval, context sufficiency checks, prompt construction, Groq generation, heuristic response validation, reference lookup, confidence calculation, and history persistence.

## Failure behaviour
- A detected greeting returns a fixed greeting.
- Matching Quran/Hadith records are returned directly.
- If no knowledge context is retrieved, the service returns a not-found response rather than calling the LLM without grounding context.
- If context is judged insufficient, the service returns an insufficient-evidence response.
- Otherwise, the LLM is called with constructed context; response validation may replace the output with a verification warning.

## Operations
Configure Groq credentials and JWT signing secrets at runtime. Verify SQLite persistence for the hosting environment. Restrict CORS to intended frontend origins. Monitor provider errors, rate limits, and latency. Never log passwords, bearer tokens, or API keys.
