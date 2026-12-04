import re
import sqlite3
from difflib import get_close_matches

from database import DB_PATH
from ai_engine import detect_emotion
from services.ranking_service import rank_results
from rag_engine import semantic_search
from services.memory_service import (
    save_memory,
    get_memory,
    get_related_topics,
)


SYNONYMS = {
    "sad": "depression",
    "depressed": "depression",
    "lonely": "depression",
    "tension": "stress",
    "worried": "stress",
    "anxious": "stress",
    "traveling": "travel prayer",
    "travelling": "travel prayer",
    "journey": "travel prayer",
    "song": "music",
    "songs": "music",
    "pray": "prayer",
    "praying": "prayer",
    "namaz": "prayer",
    "salah": "prayer",
    "roza": "fasting",
    "sawm": "fasting",
    "ramzan": "ramadan fasting",
    "sadqa": "charity sadaqah",
    "sadaqah": "charity",
    "khairat": "charity",
    "zakat": "charity",
    "maafi": "forgiveness repentance",
    "tauba": "forgiveness repentance",
    "tawbah": "forgiveness repentance",
    "wazu": "wudu",
    "wudhu": "wudu",
}


def canonicalize_query(message):
    normalized = str(message or "").lower()
    for old, new in SYNONYMS.items():
        normalized = re.sub(rf"\b{re.escape(old)}\b", new, normalized)
    return normalized


def find_best_match(user_msg, topics):
    normalized = canonicalize_query(user_msg)
    topics_sorted = sorted(topics, key=len, reverse=True)

    for topic in topics_sorted:
        if re.search(rf"\b{re.escape(topic.lower())}\b", normalized):
            return topic

    words = normalized.split()
    for word in words:
        if word in topics:
            return word

    for word in words:
        match = get_close_matches(word, topics, n=1, cutoff=0.82)
        if match:
            return match[0]

    return None


def search_database(user_msg, session_id):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        original_message = user_msg
        normalized_message = canonicalize_query(user_msg).strip()

        cursor.execute(
            """
            SELECT topic, content, detailed_content, reference
            FROM knowledge
            """
        )
        rows = cursor.fetchall()

        if not rows:
            semantic = semantic_search(original_message)
            return {"topic": None, "text": "", "related": []} if not semantic else {
                "topic": None,
                "text": "\n\n".join(item.get("text", "") for item in semantic),
                "related": []
            }

        results = [
            {"topic": topic, "content": content, "detailed": detailed, "reference": reference}
            for topic, content, detailed, reference in rows
        ]
        ranked_results = rank_results(normalized_message, results)

        topics = [row[0] for row in rows]
        if "music" in normalized_message:
            best_topic = "music"
        elif "haram" in normalized_message and "music" not in normalized_message:
            best_topic = "haram"
        else:
            best_topic = find_best_match(normalized_message, topics)

        if not best_topic and ranked_results:
            best_topic = ranked_results[0].get("topic")

        if best_topic:
            for topic, content, detailed, reference in rows:
                if topic != best_topic:
                    continue

                save_memory(session_id, topic)
                reply = detailed if detailed else content or ""
                if reference:
                    reply += f"\n\n📖 Reference: {reference}"

                emotion = detect_emotion(original_message)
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
                    "related": get_related_topics(topic)
                }

        last_topic = get_memory(session_id)
        if last_topic:
            cursor.execute(
                """
                SELECT content, detailed_content, reference
                FROM knowledge WHERE topic=?
                """,
                (last_topic,)
            )
            row = cursor.fetchone()
            if row:
                content, detailed, reference = row
                reply = detailed if detailed else content or ""
                if reference:
                    reply += f"\n\n📖 Reference: {reference}"
                return {"topic": last_topic, "text": reply, "related": []}
    finally:
        conn.close()

    semantic = semantic_search(original_message)
    return {
        "topic": None,
        "text": "\n\n".join(item.get("text", "") for item in semantic),
        "related": []
    }


def get_last_topic(session_id):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT last_topic FROM chat_memory WHERE session_id=?",
            (session_id,)
        )
        row = cursor.fetchone()
        return row[0] if row else None
    finally:
        conn.close()
