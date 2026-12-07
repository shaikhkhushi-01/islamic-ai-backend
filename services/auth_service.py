from database import DB_PATH, get_connection, INTEGRITY_ERRORS, hash_password, verify_password
from auth import create_access_token


def register_user(user):
    email = user.email.strip().lower()
    username = user.username.strip()
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE LOWER(email)=LOWER(?)", (email,))
        if cursor.fetchone():
            return None
        hashed = hash_password(user.password)
        try:
            cursor.execute(
                "INSERT INTO users(username,email,password) VALUES(?,?,?)",
                (username, email, hashed),
            )
            conn.commit()
        except INTEGRITY_ERRORS:
            # Also handles duplicate usernames and concurrent duplicate emails.
            conn.rollback()
            return None
        return True
    finally:
        conn.close()


def login_user(identifier, password):
    """Authenticate with either an email address or the account username."""
    identifier = (identifier or "").strip()
    if not identifier or not password:
        return None

    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, password
            FROM users
            WHERE email = ? COLLATE NOCASE
               OR username = ? COLLATE NOCASE
            LIMIT 1
            """,
            (identifier.lower(), identifier),
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None:
        return None
    user_id, hashed = row
    try:
        if not verify_password(password, hashed):
            return None
    except (ValueError, TypeError):
        # A malformed legacy password hash must fail closed, not crash login.
        return None
    return create_access_token({"sub": str(user_id)})
