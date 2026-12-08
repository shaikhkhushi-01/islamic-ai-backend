from services.search_service import search_database
from rag_engine import semantic_search


def _expand_query(query):
    """Add explicit Islamic-practice concepts when the question names them."""
    value = (query or "").lower()
    concepts = []
    if any(term in value for term in ("pray", "prayer", "salah", "salat", "namaz")):
        concepts.append("prayer salah worship appointed times")
    if any(term in value for term in ("fast", "fasting", "ramadan", "ramazan", "roza", "sawm")):
        concepts.append("fasting Ramadan taqwa self-restraint")
    if any(term in value for term in ("charity", "donate", "donation", "sadaqah", "zakat")):
        concepts.append("charity giving zakat sadaqah")
    return " ".join([query or "", *concepts])


def retrieve_context(user_msg, session_id, is_follow_up=False):
    """Try primary database matching, then lexical RAG if its evidence is weak."""
    result = search_database(
        user_msg,
        session_id,
        allow_memory_fallback=is_follow_up,
    ) or {}

    context = result.get("text") or ""
    related = result.get("related") or []
    topic = result.get("topic")

    # Do not let a short/weak topic hit suppress a potentially stronger RAG hit.
    from services.context_service import has_enough_context
    if not has_enough_context(context):
        matches = semantic_search(_expand_query(user_msg))
        if matches:
            parts = []
            for item in matches:
                label = item.get("topic") or "Knowledge base"
                parts.append(f"Topic: {label}\n{item.get('text', '')}")
                if item.get("reference"):
                    parts.append(f"Reference: {item['reference']}")
            fallback_context = "\n\n".join(parts)
            if has_enough_context(fallback_context):
                context = fallback_context
                related = []
                topic = matches[0].get("topic") or topic

    return {"context": context, "related": related, "topic": topic}
