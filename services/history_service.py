from database import DB_PATH, get_connection


def get_history(user_id):
    """Return a user's saved exchanges in stable chronological order."""
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, question, answer, created_at
            FROM chat_history
            WHERE user_id=?
            ORDER BY id ASC
            """,
            (user_id,),
        )
        return cursor.fetchall()
    finally:
        conn.close()


def clear_history(user_id):
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM chat_history WHERE user_id=?",
            (user_id,),
        )
        conn.commit()
    finally:
        conn.close()
