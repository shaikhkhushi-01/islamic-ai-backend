import os
import sqlite3
from dotenv import load_dotenv
from passlib.context import CryptContext

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(
    os.getenv("DATABASE_PATH", os.path.join(BASE_DIR, "islamic_ai.db"))
)
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

try:
    import psycopg
    from psycopg import IntegrityError as PostgresIntegrityError
except ImportError:  # SQLite remains available for local development and tests.
    psycopg = None
    PostgresIntegrityError = sqlite3.IntegrityError

INTEGRITY_ERRORS = (sqlite3.IntegrityError, PostgresIntegrityError)


class _CursorAdapter:
    """Keep the existing qmark SQL API working with both SQLite and Postgres."""

    def __init__(self, cursor, postgres=False):
        self._cursor = cursor
        self._postgres = postgres

    def execute(self, sql, params=()):
        if self._postgres:
            sql = sql.replace("?", "%s")
        self._cursor.execute(sql, params)
        return self

    def executemany(self, sql, params):
        if self._postgres:
            sql = sql.replace("?", "%s")
        self._cursor.executemany(sql, params)
        return self

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    @property
    def rowcount(self):
        return self._cursor.rowcount


class _ConnectionAdapter:
    def __init__(self, connection, postgres=False):
        self._connection = connection
        self._postgres = postgres

    def cursor(self):
        return _CursorAdapter(self._connection.cursor(), self._postgres)

    def execute(self, sql, params=()):
        cursor = self.cursor()
        cursor.execute(sql, params)
        return cursor

    def commit(self):
        self._connection.commit()

    def rollback(self):
        self._connection.rollback()

    def close(self):
        self._connection.close()


def get_connection(path=None):
    """Return a DB-API connection; DATABASE_URL selects hosted PostgreSQL.

    Without DATABASE_URL, the application uses its local SQLite file. Passing a
    path is retained for isolated SQLite tests and local development.
    """
    database_url = os.getenv("DATABASE_URL", "").strip()
    if database_url:
        if psycopg is None:
            raise RuntimeError("Install psycopg[binary] to use DATABASE_URL")
        connection = psycopg.connect(database_url, connect_timeout=10, sslmode="require")
        return _ConnectionAdapter(connection, postgres=True)

    sqlite_path = os.path.abspath(path or DB_PATH)
    os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)
    return _ConnectionAdapter(sqlite3.connect(sqlite_path), postgres=False)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    postgres = bool(os.getenv("DATABASE_URL", "").strip())
    primary_key = "SERIAL PRIMARY KEY" if postgres else "INTEGER PRIMARY KEY AUTOINCREMENT"

    statements = [
        f"""CREATE TABLE IF NOT EXISTS knowledge(
            id {primary_key}, topic TEXT, content TEXT, type TEXT,
            detailed_content TEXT, reference TEXT
        )""",
        f"""CREATE TABLE IF NOT EXISTS users(
            id {primary_key}, username TEXT UNIQUE, email TEXT UNIQUE,
            password TEXT, role TEXT DEFAULT 'user'
        )""",
        f"""CREATE TABLE IF NOT EXISTS chat_history(
            id {primary_key}, user_id INTEGER, question TEXT, answer TEXT,
            intent TEXT, created_at TEXT
        )""",
        f"""CREATE TABLE IF NOT EXISTS chat_memory(
            id {primary_key}, session_id TEXT, last_topic TEXT
        )""",
        f"""CREATE TABLE IF NOT EXISTS feedback(
            id {primary_key}, user_id INTEGER, question TEXT, answer TEXT,
            rating TEXT, created_at TEXT
        )""",
    ]
    try:
        for statement in statements:
            cursor.execute(statement)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def hash_password(password):
    return pwd_context.hash(password)


def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)
