import sqlite3
import os
from dotenv import load_dotenv
from passlib.context import CryptContext

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Render's local filesystem is ephemeral unless a persistent disk is mounted.
# Set DATABASE_PATH to a file on that disk (for example /var/data/islamic_ai.db).
DB_PATH = os.path.abspath(
    os.getenv("DATABASE_PATH", os.path.join(BASE_DIR, "islamic_ai.db"))
)
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS knowledge(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic TEXT,
        content TEXT,
        type TEXT,
        detailed_content TEXT,
        reference TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'user'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        question TEXT,
        answer TEXT,
        intent TEXT,
        created_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_memory(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT,
        last_topic TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        question TEXT,
        answer TEXT,
        rating TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


def hash_password(password):
    return pwd_context.hash(password)


def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)
