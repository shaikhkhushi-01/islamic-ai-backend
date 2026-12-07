import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from jose import JWTError, jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from database import DB_PATH, get_connection

load_dotenv()

# Keep authentication configuration independent from config.py: config.py also
# requires the Groq API key, which should not be needed to validate a session.
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
try:
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
except ValueError as exc:
    raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer") from exc

if ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def _require_secret_key():
    if not SECRET_KEY or not SECRET_KEY.strip():
        raise RuntimeError("SECRET_KEY is not configured")
    return SECRET_KEY


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, _require_secret_key(), algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, _require_secret_key(), algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        user_id = int(user_id)
    except (JWTError, ValueError, TypeError, RuntimeError):
        raise credentials_exception

    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, role FROM users WHERE id=?",
            (user_id,),
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None:
        raise credentials_exception

    return {"id": row[0], "username": row[1], "role": row[2]}


def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user
