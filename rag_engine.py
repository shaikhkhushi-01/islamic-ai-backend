import sqlite3
import re
from rapidfuzz import fuzz

from database import DB_PATH


# Lightweight lexical retrieval. This is intentionally not described as
# embedding-based semantic retrieval.
index = None
texts = []

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "what", "why", "how", "when", "where", "who", "which", "can", "could",
    "would", "should", "i", "we", "you", "me", "my", "our", "in", "on",
    "at", "to", "of", "for", "and", "or", "about", "please", "tell", "explain",
    "ka", "ki", "ke", "hai", "hain", "mein", "se", "kya", "kyun", "kaise",
    "ko", "aur", "jata", "jati", "jaata", "jaati"
}


def normalize_text(text):
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def get_words(text):
    words = normalize_text(text).split()
    meaningful = {word for word in words if word not in STOP_WORDS and len(word) > 1}
    return meaningful or set(words)


def calculate_score(query, text):
    query_words = get_words(query)
    text_words = get_words(text)
    if not query_words or not text_words:
        return 0.0

    overlap = len(query_words.intersection(text_words))
    query_coverage = overlap / len(query_words)
    text_precision = overlap / len(text_words)
    fuzzy_score = fuzz.token_set_ratio(
        " ".join(sorted(query_words)),
        " ".join(sorted(text_words))
    ) / 100.0

    score = query_coverage * 55.0 + text_precision * 15.0 + fuzzy_score * 30.0
    return round(min(score, 100.0), 2)


def build_index():
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT topic, detailed_content, content FROM knowledge")
        rows = cursor.fetchall()
    finally:
        conn.close()

    chunks = []
    chunk_size = 700
    for topic, detailed, content in rows:
        body = detailed if detailed else content
        if not body:
            continue

        # Keep topic metadata separate from the returned evidence text.
        # The topic is still included during scoring so topic-only queries
        # can match without polluting the answer with a duplicate topic line.
        body = str(body)
        for start in range(0, len(body), chunk_size):
            chunk = body[start:start + chunk_size].strip()
            if chunk:
                chunks.append({"topic": topic, "text": chunk})

    return None, chunks

def initialize_rag():
    global index, texts
    if not texts:
        index, texts = build_index()
    return index, texts


def semantic_search(query, top_k=3, min_score=28.0):
    """Return relevant lexical/fuzzy matches above a minimum score."""
    global index, texts
    if not texts:
        initialize_rag()
    if not texts:
        return []

    scored_results = []
    for item in texts:
        searchable_text = f"{item.get('topic') or ''}\\n{item['text']}"
        score = calculate_score(query, searchable_text)
        if score >= min_score:
            scored_results.append((score, item))

    scored_results.sort(key=lambda pair: pair[0], reverse=True)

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
