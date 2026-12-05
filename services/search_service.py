import re
import sqlite3

from database import DB_PATH
from ai_engine import detect_emotion
from services.text_matching import topic_score
from services.memory_service import save_memory, get_memory, get_related_topics


FOLLOW_UP_RE = re.compile(
    r"^(and|also|what about|tell me more|explain more|why|how about|"
    r"what if|can you explain|more about|that|this|it|they|them)\\b",
    re.IGNORECASE,
)


def find_best_match(user_msg, topics):
    ranked = [
        (topic_score(user_msg, topic), topic)
        for topic in topics
    ]
    ranked.sort(key=lambda item: item[0], reverse=True)
    if ranked and ranked[0][0] >= 60:
        return ranked[0][1]
    return None


def search_database(user_msg, session_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT topic, content, detailed_content, reference FROM knowledge"
        )
        rows = cursor.fetchall()
        if not rows:
            return {"topic": None, "text": "", "related": []}

        topics = [row[0] for row in rows if row[0]]
        best_topic = find_best_match(user_msg, topics)

        if best_topic:
            for topic, content, detailed, reference in rows:
                if topic != best_topic:
                    continue
                save_memory(session_id, topic)
                reply = detailed if detailed else (content or "")
                if reference:
                    reply += f"\n\n📖 Reference: {reference}"

                # Add emotional support only for whole-word emotion signals.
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

        # Use conversation memory only for an explicit follow-up, never
        # as a fallback for a new standalone question.
        if FOLLOW_UP_RE.search((user_msg or "").strip()):
            last_topic = get_memory(session_id)
            if last_topic:
                cursor.execute(
                    "SELECT content, detailed_content, reference "
                    "FROM knowledge WHERE topic=?",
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
                        "related": get_related_topics(last_topic),
                    }

        return {"topic": None, "text": "", "related": []}
    finally:
        conn.close()


def get_last_topic(session_id):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT last_topic FROM chat_memory WHERE session_id=?",
            (session_id,),
        )
        row = cursor.fetchone()
        return row[0] if row else None
    finally:
        conn.close()
