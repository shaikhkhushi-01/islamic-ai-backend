# API reference

The live OpenAPI schema is available at `/docs` when the backend is running.

All paths below are relative to the backend base URL. Protected endpoints require `Authorization: Bearer <access_token>`.

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/` | No | Basic service status |
| GET | `/health` | No | Health status |
| POST | `/register` | No | Register a user |
| POST | `/login` | No | Obtain JWT bearer token |
| POST | `/chat` | User | Submit an assistant question |
| GET | `/history` | User | Read current user's chat history |
| DELETE | `/clear` | User | Clear current user's chat history |
| POST | `/feedback/` | User | Submit answer feedback |
| POST | `/admin/add` | Admin | Add a knowledge topic |
| GET | `/dashboard` | Admin | Read dashboard statistics |
| GET | `/top-questions` | Admin | Read frequently asked questions |

## Request formats

### Register — `POST /register`

JSON body (fields defined by `models.schemas.RegisterUser`):

```json
{
  "username": "sample-user",
  "email": "user@example.com",
  "password": "use-a-strong-password"
}
```

### Login — `POST /login`

Form URL-encoded, not JSON:

```text
username=user@example.com
password=your-password
```

Successful response:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

### Chat — `POST /chat`

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
  "message": "What is Tawheed in Islam?"
}
```

The exact response schema is produced by the chat service and may include reply text, related topics, source metadata or confidence-style metadata depending on the selected source path.

### Feedback — `POST /feedback/`

```json
{
  "question": "What is Tawheed?",
  "answer": "Example answer",
  "rating": "helpful"
}
```

### Admin knowledge entry — `POST /admin/add`

Multipart/form fields: `topic`, `content`, optional `detailed`, optional `reference`. Requires an authenticated user with the admin role.

## Error handling notes

FastAPI validation errors are returned for invalid request bodies/forms. Authentication failures are expected to return 401 and insufficient admin role returns 403. Registration/login service errors are surfaced by their route handlers.

For the authoritative current request/response schemas, inspect the Pydantic models and the running OpenAPI document; this page intentionally avoids inventing fields not guaranteed by those models.
