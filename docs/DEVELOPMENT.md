# Developer guide

## Prerequisites

- Python version compatible with the pinned/runtime dependencies in `requirements.txt`
- A Groq API key
- A long random JWT secret
- Git

## Local setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env` in the repository root:

```env
SECRET_KEY=<long-random-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=<groq-api-key>
ADMIN_EMAIL=<optional-initial-admin-email>
ADMIN_USERNAME=<optional-initial-admin-username>
ADMIN_PASSWORD=<optional-strong-initial-admin-password>
```

The three admin variables are optional and are used only when creating an admin in a fresh database. Startup does not reset an existing admin password.

Start the backend:

```bash
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation and `http://127.0.0.1:8000/health` for a health check.

## Run automated tests

```bash
python -m unittest discover -s tests -v
```

Tests use temporary SQLite databases and do not connect to or modify the production database.

## Where to make a change

| Task | Start here |
|---|---|
| Add or change an HTTP endpoint | Relevant file in `routes/` |
| Implement business logic | Matching module in `services/` |
| Change request validation | `models/schemas.py` |
| Change SQLite schema | `database.py` |
| Change login/token behaviour | `services/auth_service.py` and `auth.py` |
| Change knowledge ranking | `rag_engine.py` |
| Change LLM provider/model/prompt call | `ai_engine.py` and chat service |
| Change CORS or router registration | `main.py` |
| Change environment settings | `config.py` and deployment environment |

## Safe change workflow

1. Create a feature branch from the current `main`.
2. Read the route, service, model and frontend call sites before editing a contract.
3. Preserve existing response fields unless a coordinated frontend change is included.
4. Add focused tests for changed behaviour.
5. Run import/startup checks and endpoint tests with test credentials/data.
6. Review the diff for secrets, database migrations, accidental generated files and unrelated changes.
7. Deploy only after the pull request is reviewed and smoke-tested.

## Manual smoke-test checklist

- [ ] Backend starts with configured environment variables.
- [ ] `GET /health` returns a healthy status.
- [ ] A new user can register.
- [ ] Login returns a bearer token using email in the OAuth2 `username` form field.
- [ ] An authenticated user can submit a chat request.
- [ ] Quran/Hadith-specific sample questions exercise their intended source path.
- [ ] Chat history is scoped to the authenticated user.
- [ ] Non-admin users cannot access admin endpoints.
- [ ] Admin can add a knowledge topic.
- [ ] Feedback can be submitted.
- [ ] Frontend login and chat work against the deployed API.

Do not run destructive tests against the production database. Use a disposable local/test database.
