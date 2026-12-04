from services.search_service import search_database
from rag_engine import semantic_search
from quran_engine import search_quran
from hadith_engine import search_hadith


def retrieve_context(user_msg, session_id):
    """Prefer one direct knowledge-base match; use RAG only as a fallback.

    The previous implementation concatenated the keyword result, every RAG
    result, Quran matches and Hadith matches. This created duplicated and
    occasionally unrelated context for the language model.
    """
    result = search_database(user_msg, session_id) or {}
    direct_text = (result.get("text") or "").strip()

    if direct_text:
        return {
            "context": direct_text,
            "related": result.get("related") or [],
            "topic": result.get("topic"),
        }

    semantic = semantic_search(user_msg, top_k=2)
    semantic_parts = []
    seen = set()
    for item in semantic or []:
        if not isinstance(item, dict):
            continue
        topic = item.get("topic")
        text = (item.get("text") or "").strip()
        key = (topic, text)
        if not text or key in seen:
            continue
        seen.add(key)
        semantic_parts.append(f"Topic: {topic or 'Islamic knowledge'}\n{text}")

    if semantic_parts:
        first_topic = semantic[0].get("topic") if semantic and isinstance(semantic[0], dict) else None
        return {
            "context": "\n\n".join(semantic_parts),
            "related": [],
            "topic": first_topic,
        }

    # Quran and Hadith are last-resort context sources here. The chat service
    # checks them directly first and returns a direct citation when matched.
    quran = search_quran(user_msg)
    hadith = search_hadith(user_msg)
    source_parts = []

    for verse in quran or []:
        source_parts.append(
            f"Quran: {verse.get('surah', '')} ({verse.get('ayah', '')})\n"
            f"{verse.get('text', '')}"
        )

    for item in hadith or []:
        source_parts.append(
            f"Hadith: {item.get('book', '')} ({item.get('number', '')})\n"
            f"{item.get('text', '')}"
        )

    return {
        "context": "\n\n".join(part for part in source_parts if part.strip()),
        "related": [],
        "topic": None,
    }
