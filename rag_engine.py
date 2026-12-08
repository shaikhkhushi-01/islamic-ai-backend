import database

# Preserve the patchable DB_PATH symbol used by legacy tests while following
# runtime DATABASE_PATH changes made by the application.
DB_PATH = database.DB_PATH
_INITIAL_DB_PATH = DB_PATH
from services.text_matching import normalize_text, relevance_score, tokenize


# Lightweight lexical/fuzzy baseline. These thresholds are explicit and testable.
MIN_RELEVANCE_SCORE = 38.0
MIN_QUERY_COVERAGE = 0.34
MAX_RESULTS = 3
CHUNK_SIZE = 700

index = None
texts = []


def split_into_chunks(text, chunk_size=CHUNK_SIZE):
    """Split on paragraph boundaries first, then enforce a deterministic size cap."""
    text = (text or "").strip()
    if not text:
        return []

    paragraphs = [part.strip() for part in text.splitlines() if part.strip()]
    if not paragraphs:
        paragraphs = [text]

    chunks = []
    current = ""
    for paragraph in paragraphs:
        while len(paragraph) > chunk_size:
            piece, paragraph = paragraph[:chunk_size], paragraph[chunk_size:]
            if current:
                chunks.append(current)
                current = ""
            chunks.append(piece.strip())

        if not paragraph:
            continue
        if not current:
            current = paragraph
        elif len(current) + 2 + len(paragraph) <= chunk_size:
            current += "\\n\\n" + paragraph
        else:
            chunks.append(current)
            current = paragraph

    if current:
        chunks.append(current)
    return chunks


def normalize_for_search(text):
    return normalize_text(text)


def get_words(text):
    return set(tokenize(text))


def calculate_score(query, text):
    score, coverage = relevance_score(query, text)
    if coverage < MIN_QUERY_COVERAGE:
        return 0.0
    return score


def build_index():
    # Use the shared database adapter; direct sqlite3.connect bypasses
    # DATABASE_URL and reads an empty ephemeral SQLite file on hosted Postgres.
    conn = database.get_connection(DB_PATH if DB_PATH != _INITIAL_DB_PATH else database.DB_PATH)
    try:
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT topic, detailed_content, content, reference
                FROM knowledge
                """
            )
            rows = cursor.fetchall()
        except Exception as exc:
            # Keep compatibility with older/local SQLite fixtures created
            # before the knowledge.reference column was introduced.
            message = str(exc).lower()
            missing_reference = (
                "reference" in message
                and ("no such column" in message or "does not exist" in message)
            )
            if not missing_reference:
                raise
            cursor.execute(
                """
                SELECT topic, detailed_content, content
                FROM knowledge
                """
            )
            rows = [(*row, "") for row in cursor.fetchall()]
    except Exception as exc:
        message = str(exc).lower()
        if "no such table: knowledge" in message or (
            "knowledge" in message and "does not exist" in message
        ):
            return None, []
        raise
    finally:
        conn.close()

    chunks = []
    for topic, detailed, content, reference in rows:
        source_text = detailed if detailed else content
        if not source_text:
            continue
        for chunk_number, chunk in enumerate(split_into_chunks(str(source_text))):
            chunks.append(
                {
                    "topic": topic or "",
                    "text": chunk,
                    "reference": reference or "",
                    "chunk_id": f"{topic or 'unknown'}:{chunk_number}",
                }
            )
    return None, chunks


def initialize_rag():
    global index, texts
    if not texts:
        index, texts = build_index()
    return index, texts


def semantic_search(query):
    """Return only evidence-bearing lexical matches, at most one chunk per topic."""
    global index, texts
    if not texts:
        initialize_rag()
    if not texts:
        return []

    scored = []
    for item in texts:
        searchable = f"{item.get('topic', '')}\\n{item.get('text', '')}"
        score, coverage = relevance_score(query, searchable)
        if score < MIN_RELEVANCE_SCORE or coverage < MIN_QUERY_COVERAGE:
            continue
        result = dict(item)
        result["score"] = score
        result["query_coverage"] = coverage
        scored.append(result)

    scored.sort(key=lambda item: item["score"], reverse=True)

    # Avoid mixing multiple chunks from one topic into a single answer context.
    results, seen_topics = [], set()
    for item in scored:
        topic_key = (item.get("topic") or "").casefold()
        if topic_key in seen_topics:
            continue
        seen_topics.add(topic_key)
        results.append(item)
        if len(results) >= MAX_RESULTS:
            break
    return results


def refresh_index():
    global index, texts
    index = None
    texts = []
    return initialize_rag()
