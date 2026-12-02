# Security Notes

## Secrets
- Never commit .env, API keys, JWT secrets, passwords, or production database files.
- Generate a high-entropy, unique SECRET_KEY for each environment.
- Rotate any credential that has ever been committed or shared.
- Restrict access to deployment environment variables.

## Admin bootstrap
The seed service must not create a predictable administrator password or reset an administrator password on every startup. Optional ADMIN_EMAIL, ADMIN_USERNAME, and ADMIN_PASSWORD variables may create an initial admin only when all are supplied and no account with that email exists. Existing accounts must not have their password overwritten at startup.

Removing the default seed does not rotate credentials in an already-deployed database. If a known default admin was previously created, change its password through a controlled process or use a secure administrative reset procedure.

## Authentication
Passwords must be hashed. JWT signing secrets must remain backend-only. Protected routes must enforce authentication and admin role checks server-side. Add rate limiting to login/registration and validate password lengths.

## CORS and transport
Use HTTPS in production and restrict CORS to exact trusted frontend origins. Avoid wildcard origins when credentials are enabled.

## Data and logging
Do not log tokens, passwords, API keys, or unnecessary personal data. Define retention/deletion policies for chat history and feedback. Restrict database and backup access.

## Deployment checklist
- [ ] Unique production SECRET_KEY configured.
- [ ] GROQ_API_KEY configured as a protected variable.
- [ ] No secrets committed to Git history.
- [ ] Demo/default admin credentials rotated.
- [ ] CORS allowlist reviewed.
- [ ] HTTPS enabled.
- [ ] Database persistence/backups verified.
- [ ] Authentication and authorization tests added.
