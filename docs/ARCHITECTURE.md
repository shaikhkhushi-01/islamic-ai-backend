# Architecture

## System boundary
A browser frontend communicates with a Python FastAPI backend. The backend owns authentication, chat orchestration, retrieval, LLM requests, persistence, admin operations, and feedback.

## Main request path
1. The browser sends a request to a FastAPI route.
2. Protected endpoints resolve the bearer token through the authentication dependency.
3. The chat route passes the message and user identity to the chat service.
4. The chat service handles greetings and attempts direct Quran/Hadith lookup.
5. If direct lookup has no result, the service retrieves context from the SQLite knowledge base using retrieval services and the lightweight lexical/fuzzy engine.
6. The prompt builder combines the question and retrieved context.
7. The AI engine sends the prompt to Groq.
8. The response-validation function checks generated text.
9. Available topic reference information is attached and chat history is stored.

## Components
| Component | Responsibility |
|---|---|
| main.py | FastAPI app, CORS, route registration, startup initialization |
| routes/ | HTTP endpoints for chat, auth, admin, history, feedback |
| services/chat_service.py | Chat orchestration and response assembly |
| rag_engine.py | Chunking and lexical/fuzzy scoring over knowledge text |
| quran_engine.py / hadith_engine.py | Direct Quran and Hadith search |
| services/prompt_service.py | Prompt construction |
| ai_engine.py | Greeting/intent helpers and Groq inference |
| services/safety_service.py | Heuristic response validation |
| services/citation_service.py | Reference extraction and topic reference lookup |
| database.py | SQLite schema initialization and password hashing |
| auth.py / services/auth_service.py | JWT authentication and account operations |

## Persistence
SQLite stores user accounts, knowledge records, chat history, chat memory, and feedback. Production deployments must verify persistent storage; local SQLite data may not survive redeploys or instance replacement.

## Trust boundaries
Browser input is untrusted. Retrieved knowledge is not automatically verified truth. LLM output is probabilistic and is not authoritative religious guidance. Secrets belong in deployment environment variables. Admin routes must enforce server-side role checks.
