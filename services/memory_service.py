from difflib import get_close_matches

import database

# Compatibility alias for existing tests and callers that patch this symbol.
DB_PATH = database.DB_PATH
_INITIAL_DB_PATH = DB_PATH

def _connection():
    path = DB_PATH if DB_PATH != _INITIAL_DB_PATH else database.DB_PATH
    return database.get_connection(path)


def save_memory(session_id, topic):

    conn = _connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM chat_memory WHERE session_id=?",
        (session_id,)
    )

    cursor.execute(
        """
        INSERT INTO chat_memory(session_id,last_topic)
        VALUES(?,?)
        """,
        (
            session_id,
            topic
        )
    )

    conn.commit()
    conn.close()


def get_memory(session_id):

    conn = _connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT last_topic
        FROM chat_memory
        WHERE session_id=?
        """,
        (session_id,)
    )

    row = cursor.fetchone()

    conn.close()

    if row:
        return row[0]

    return None


def get_related_topics(current_topic):

    conn = _connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT topic,type
        FROM knowledge
        """
    )

    rows = cursor.fetchall()

    conn.close()

    current_type = None

    for topic, topic_type in rows:
        if topic == current_topic:
            current_type = topic_type
            break

    if current_type is None:
        return []

    # Related suggestions must be genuinely close in wording. The previous
    # 0.30 cutoff allowed unrelated short labels such as "music" for "trust".
    candidates = [
        topic
        for topic, topic_type in rows
        if topic_type == current_type and topic != current_topic
    ]

    return get_close_matches(
        current_topic,
        candidates,
        n=5,
        cutoff=0.65,
    )
