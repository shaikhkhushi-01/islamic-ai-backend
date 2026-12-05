import re
import sqlite3

from database import DB_PATH
from services.text_matching import tokens, topic_score, text_score


index = None
texts = []


def normalize_text(text):
    return " ".join(re.sub(r"[^a-z0-9\\s]", " ", (text or "").lower()).split())


def get_words(text):
    return tokens(text)


def calculate_score(query, text):
    query_terms = tokens(query)
    if not query_terms:
        return 0
    score = text_score(query, text)
    return max(score, topic_score(query, text))


def build_index():
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT topic, detailed_content, content FROM knowledge"
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    chunks = []
    chunk_size = 700
    for topic, detailed, content in rows:
        source = detailed if detailed else content
        if not source:
            continue
        source = str(source)
        for start in range(0, len(source), chunk_size):
            chunk = source[start:start + chunk_size]
            if chunk.strip():
                chunks.append({"topic": topic, "text": chunk})
    return None, chunks


def initialize_rag():
    global index, texts
    if not texts:
        index, texts = build_index()
    return index, texts


def semantic_search(query):
    global index, texts
    if not texts:
        initialize_rag()
    if not texts:
        return []

    scored = []
    for item in texts:
        topic_relevance = topic_score(query, item.get("topic", ""))
        text_relevance = text_score(query, item.get("text", ""))
        score = max(topic_relevance, text_relevance)
        # Require at least one meaningful query term to match.
        if score >= 60:
            scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)

    # Keep only the strongest distinct topics; do not flood the prompt.
    selected = []
    seen_topics = set()
    for score, item in scored:
        topic = (item.get("topic") or "").strip().lower()
        if topic in seen_topics:
            continue
        seen_topics.add(topic)
        selected.append(item)
        if len(selected) == 2:
            break
    return selected


def refresh_index():
    global index, texts
    index = None
    texts = []
    initialize_rag()
