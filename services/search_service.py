import sqlite3

from database import DB_PATH
from ai_engine import detect_emotion
from services.ranking_service import rank_results
from services.memory_service import (
    save_memory,
    get_memory,
    get_related_topics,
)


def find_best_match(user_msg, topics):
    """Prefer a real phrase/topic match; do not fuzzy-map arbitrary words."""
    message = user_msg.lower().strip()
    topics_sorted = sorted(topics, key=len, reverse=True)
    for topic in topics_sorted:
        topic_text = (topic or "").lower().strip()
        if topic_text and topic_text in message:
            return topic
    return None


def search_database(user_msg, session_id, allow_memory_fallback=False):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT topic, content, detailed_content, reference
            FROM knowledge
            """
        )
        rows = cursor.fetchall()

        if not rows:
            return {"topic": None, "text": "", "related": []}

        results = [
            {
                "topic": topic,
                "content": content,
                "detailed": detailed,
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
                    reply += (
                        "\n\n🤲 Dua: Allahumma inni a'udhu bika "
                        "minal-hammi wal-hazan."
                    )
                elif emotion == "anxiety":
                    reply += "\n\n📿 Zikr: Hasbunallahu wa ni'mal wakeel."
                elif emotion == "guilt":
                    reply += (
                        "\n\n🕊 Tawbah: Say Astaghfirullah sincerely "
                        "and turn back to Allah."
                    )
                elif emotion == "anger":
                    reply += (
                        "\n\n📜 Reminder: Control anger and seek refuge "
                        "in Allah."
                    )

                return {
                    "topic": topic,
                    "text": reply,
                    "related": get_related_topics(topic),
                }

        # Conversation memory is only valid for an explicit follow-up.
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
                    return {"topic": last_topic, "text": reply, "related": []}

        return {"topic": None, "text": "", "related": []}
    finally:
        conn.close()


def get_last_topic(session_id):
    conn = sqlite3.connect(DB_PATH)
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
