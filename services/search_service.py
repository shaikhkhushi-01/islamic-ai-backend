from database import DB_PATH, get_connection
from ai_engine import detect_emotion
from services.ranking_service import rank_results
from services.text_matching import tokenize
from services.memory_service import (
    save_memory,
    get_memory,
    get_related_topics,
)


def find_best_match(user_msg, topics):
    """Match normalized topic tokens, never raw substrings."""
    query_tokens = set(tokenize(user_msg))
    candidates = []
    for topic in topics:
        topic_tokens = set(tokenize(topic))
        if topic_tokens and topic_tokens.issubset(query_tokens):
            candidates.append((len(topic_tokens), len(" ".join(topic_tokens)), topic))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][2]


def _knowledge_references(reference_text):
    if not reference_text:
        return []
    return [
        {"label": item.strip(), "type": "knowledge"}
        for item in str(reference_text).split(";")
        if item.strip()
    ]


def search_database(user_msg, session_id, allow_memory_fallback=False):
    # Use the shared adapter so hosted PostgreSQL and local SQLite read the same DB.
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT topic, content, detailed_content, reference
                FROM knowledge
                """
            )
            rows = cursor.fetchall()
        except Exception as exc:
            # Scripture retrieval can still answer when an isolated or newly
            # provisioned database has not yet created the knowledge table.
            message = str(exc).lower()
            if "no such table: knowledge" in message or (
                "knowledge" in message and "does not exist" in message
            ):
                return {
                    "topic": None, "text": "", "related": [],
                    "reference": "", "references": [],
                }
            raise

        if not rows:
            return {
                "topic": None, "text": "", "related": [],
                "reference": "", "references": [],
            }

        results = [
            {
                "topic": topic,
                "content": content,
                "detailed": detailed,
                "detailed_content": detailed,
                "reference": reference,
            }
            for topic, content, detailed, reference in rows
        ]
        ranked_results = rank_results(user_msg, results)
        topics = [row[0] for row in rows]
        best_topic = find_best_match(user_msg, topics)

        if not best_topic and ranked_results:
            best_topic = ranked_results[0].get("topic")

        if best_topic:
            for topic, content, detailed, reference in rows:
                if topic != best_topic:
                    continue

                save_memory(session_id, topic)
                reply = detailed if detailed else (content or "")
                if reference:
                    reply += f"\n\n📖 Reference: {reference}"

                emotion = detect_emotion(user_msg)
                if emotion == "sad":
                    reply += "\n\n🤲 Dua: Allahumma inni a'udhu bika minal-hammi wal-hazan."
                elif emotion == "anxiety":
                    reply += "\n\n📿 Zikr: Hasbunallahu wa ni'mal wakeel."
                elif emotion == "guilt":
                    reply += "\n\n🕊 Tawbah: Say Astaghfirullah sincerely and turn back to Allah."
                elif emotion == "anger":
                    reply += "\n\n📜 Reminder: Control anger and seek refuge in Allah."

                return {
                    "topic": topic,
                    "text": reply,
                    "related": get_related_topics(topic),
                    "reference": reference or "",
                    "references": _knowledge_references(reference),
                }

        if allow_memory_fallback:
            last_topic = get_memory(session_id)
            if last_topic:
                cursor.execute(
                    """
                    SELECT content, detailed_content, reference
                    FROM knowledge
                    WHERE topic=?
                    """,
                    (last_topic,),
                )
                row = cursor.fetchone()
                if row:
                    content, detailed, reference = row
                    reply = detailed if detailed else (content or "")
                    if reference:
                        reply += f"\n\n📖 Reference: {reference}"
                    return {
                        "topic": last_topic,
                        "text": reply,
                        "related": [],
                        "reference": reference or "",
                        "references": _knowledge_references(reference),
                    }

        return {
            "topic": None, "text": "", "related": [],
            "reference": "", "references": [],
        }
    finally:
        conn.close()


def get_last_topic(session_id):
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT last_topic
            FROM chat_memory
            WHERE session_id=?
            """,
            (session_id,),
        )
        row = cursor.fetchone()
        return row[0] if row else None
    finally:
        conn.close()
