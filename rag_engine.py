import sqlite3
import re
from rapidfuzz import fuzz

from database import DB_PATH


# Lightweight lexical retrieval. This is not an embedding-based semantic model.
index = None
texts = []

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "what", "why", "how", "when", "where", "who", "which", "can", "could",
    "would", "should", "i", "we", "you", "me", "my", "our", "in", "on",
    "at", "to", "of", "for", "and", "or", "about", "please", "tell", "explain"
}


def normalize_text(text):
    """Normalize text for lightweight lexical matching."""
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def get_words(text):
    words = normalize_text(text).split()
    meaningful = {word for word in words if word not in STOP_WORDS and len(word) > 1}
    # Keep short/all-stopword queries usable rather than producing an empty set.
    return meaningful or set(words)


def calculate_score(query, text):
    query_words = get_words(query)
    text_words = get_words(text)
    if not query_words or not text_words:
        return 0.0

    overlap = len(query_words.intersection(text_words))
    query_coverage = overlap / len(query_words)
    text_precision = overlap / len(text_words)

    # Fuzzy score helps with spelling variation, but cannot dominate lexical evidence.
    fuzzy_score = fuzz.token_set_ratio(
        " ".join(sorted(query_words)),
        " ".join(sorted(text_words))
    ) / 100.0

    score = (
        query_coverage * 55.0
        + text_precision * 15.0
        + fuzzy_score * 30.0
    )
    return round(min(score, 100.0), 2)


def build_index():
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT topic, detailed_content, content
            FROM knowledge
            """
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    chunks = []
    chunk_size = 700
    for topic, detailed, content in rows:
        text = detailed if detailed else content
        if not text:
            continue

        text = str(text)
        for start in range(0, len(text), chunk_size):
            chunk = text[start:start + chunk_size].strip()
            if chunk:
                chunks.append({"topic": topic, "text": chunk})

    return None, chunks


def initialize_rag():
    global index, texts
    if not texts:
        index, texts = build_index()
    return index, texts


def semantic_search(query, top_k=3, min_score=28.0):
    """Return only candidates with a minimum lexical relevance score."""
    global index, texts
    if not texts:
        initialize_rag()
    if not texts:
        return []

    scored_results = []
    for item in texts:
        score = calculate_score(query, item["text"])
        if score >= min_score:
            scored_results.append((score, item))

    scored_results.sort(key=lambda pair: pair[0], reverse=True)

    # Avoid returning multiple adjacent chunks from the same topic.
    results = []
    seen = set()
    for score, item in scored_results:
        topic = item.get("topic")
        if topic in seen:
            continue
        seen.add(topic)
        results.append(item)
        if len(results) >= max(1, top_k):
            break
    return results


def refresh_index():
    global index, texts
    index = None
    texts = []
    initialize_rag()
