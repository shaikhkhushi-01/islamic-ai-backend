def get_reference(topic: str):
    """Read a topic's citation from the configured SQLite/PostgreSQL adapter."""
    if not topic:
        return ""

    from database import DB_PATH, get_connection

    conn = None
    try:
        conn = get_connection(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT reference FROM knowledge WHERE topic=?",
            (topic,),
        )
        row = cursor.fetchone()
        return row[0] if row and row[0] else ""
    except Exception:
        return ""
    finally:
        if conn:
            conn.close()
