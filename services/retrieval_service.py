from services.search_service import search_database
from rag_engine import semantic_search


def retrieve_context(user_msg, session_id, is_follow_up=False):
    """Retrieve one primary topic first; use lexical RAG only when needed.

    Combining an exact topic answer with unrelated top-k chunks was a source of
    polluted answers, so the fallback is intentionally mutually exclusive.
    """
    result = search_database(
        user_msg,
        session_id,
        allow_memory_fallback=is_follow_up,
    ) or {}

    context = result.get("text") or ""
    related = result.get("related") or []
    topic = result.get("topic")

    if not context:
        matches = semantic_search(user_msg)
        parts = []
        for item in matches:
            label = item.get("topic") or "Knowledge base"
            parts.append(f"Topic: {label}\n{item.get('text', '')}")
            if item.get("reference"):
                parts.append(f"Reference: {item['reference']}")
        context = "\n\n".join(parts)
        if matches and not topic:
            topic = matches[0].get("topic")

    return {
        "context": context,
        "related": related,
        "topic": topic,
    }
