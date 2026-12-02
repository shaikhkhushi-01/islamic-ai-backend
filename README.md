# Islamic AI Assistant

A source-grounded Islamic question-answering application built with Python, FastAPI, SQLite, and Groq-hosted LLM inference. The repository contains the backend API and a lightweight HTML/CSS/JavaScript frontend.

> Educational information only. This application is not a fatwa authority. Religious answers—especially jurisprudential questions—must be verified with qualified scholars and primary sources.

## Project at a glance

- FastAPI backend with chat, authentication, history, feedback, and admin routes.
- Quran and Hadith lookup modules plus a SQLite knowledge base.
- RAG-style orchestration: query rewriting, context retrieval, lexical/fuzzy matching, prompt construction, Groq generation, and heuristic response validation.
- SQLite persistence for users, knowledge, chat history, chat memory, and feedback.
- HTML/CSS/JavaScript frontend (not React).

## Important implementation facts

The current rag_engine.py is a lightweight lexical/fuzzy retrieval implementation. It is not an embedding-based semantic search system: it does not create transformer embeddings, use FAISS, or connect to a vector database. It chunks knowledge text into pieces of up to 700 characters, combines query-token overlap (65%) with RapidFuzz token-set similarity (35%), and returns up to three top-scoring chunks.

The AI engine currently calls the Groq model llama-3.3-70b-versatile. The response validation and confidence services are heuristic checks, not calibrated probabilities or formal hallucination detectors.

## Architecture

    Browser UI (HTML/CSS/JavaScript)
                 |
                 v
             FastAPI routes
                 |
           Authentication
                 |
                 v
             Chat service
             /    |     \
            v     v      v
          Quran Hadith Knowledge retrieval
          search search (SQLite + lexical/fuzzy)
                              |
                              v
                         Prompt builder
                              |
                              v
                         Groq LLM API
                              |
                              v
                    Response validation
                              |
                              v
                 Reference / history / response

See docs/ARCHITECTURE.md, docs/SYSTEM_DESIGN.md, and docs/RAG_PIPELINE.md.

## Repository layout

    .
    ├── main.py
    ├── config.py
    ├── database.py
    ├── auth.py
    ├── ai_engine.py
    ├── rag_engine.py
    ├── routes/
    ├── services/
    ├── models/
    ├── utils/
    ├── docs/
    └── tests/

## Run locally

Requirements: Python 3.10+ and a Groq API key.

    git clone https://github.com/shaikhkhushi-01/islamic-ai-backend.git
    cd islamic-ai-backend
    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt

Copy .env.example to .env and configure real values:
- SECRET_KEY: long, random JWT signing secret.
- ALGORITHM: JWT signing algorithm (HS256 in the example).
- GROQ_API_KEY: Groq API key.
- ADMIN_EMAIL, ADMIN_USERNAME, ADMIN_PASSWORD: optional initial-admin bootstrap values. They are used only when all are supplied and that email does not already exist; startup must not reset existing passwords.

Start the backend:

    uvicorn main:app --reload

Local endpoints:
- API root: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- OpenAPI: http://127.0.0.1:8000/docs

## Tests

Run pytest -q. The included unit tests cover deterministic retrieval normalization and scoring only. They are not an end-to-end answer-quality benchmark.

## Evaluation status

No verified labelled evaluation dataset or reproducible end-to-end benchmark is currently included. No accuracy, faithfulness, citation precision, hallucination-rate, multilingual-quality, or latency result is claimed. See docs/EVALUATION.md for a transparent evaluation protocol.

## Security

Keep secrets in environment variables; never commit .env, API keys, database files, or production credentials. Use a unique production SECRET_KEY, rotate exposed credentials, and restrict CORS to trusted origins. Review docs/SECURITY.md before deployment.

## Live deployment

- Frontend: https://islamic-ai-frontend.vercel.app/
- Backend: https://islamic-ai-backend-b4z6.onrender.com/

## Limitations and responsible use

Retrieval can miss paraphrases or return irrelevant context. LLM output can be wrong or unsupported. Quran/Hadith coverage depends on the bundled data and search logic. The confidence and response-validation modules are heuristic. This software is not a substitute for qualified Islamic scholarship or professional advice. Read docs/LIMITATIONS.md.

## Contributing

Add tests where practical, document source/data provenance, preserve privacy and licence requirements, and do not make performance claims without reproducible evidence.
