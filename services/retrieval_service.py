from services.search_service import search_database
from rag_engine import semantic_search


def _concept_query(query):
    value = (query or "").lower()
    if any(term in value for term in ("pray", "prayer", "salah", "salat", "namaz")):
        return "prayer salah worship appointed times"
    if any(term in value for term in ("fast", "fasting", "ramadan", "ramazan", "roza", "sawm")):
        return "fasting Ramadan taqwa self-restraint"
    if any(term in value for term in ("charity", "donate", "donation", "sadaqah", "zakat")):
        return "charity giving zakat sadaqah"
    return ""


def retrieve_context(user_msg, session_id, is_follow_up=False):
    """Return substantive knowledge context plus its original source metadata."""
    result = search_database(
        user_msg,
        session_id,
        allow_memory_fallback=is_follow_up,
    ) or {}

    context = result.get("text") or ""
    related = result.get("related") or []
    topic = result.get("topic")
    references = list(result.get("references") or [])

    from services.context_service import has_enough_context
    if not has_enough_context(context):
        matches = semantic_search(user_msg) or []
        if not matches:
            concept_query = _concept_query(user_msg)
            if concept_query:
                matches = semantic_search(concept_query) or []

        if matches:
            parts = []
            for item in matches:
                label = item.get("topic") or "Knowledge base"
                parts.append(f"Topic: {label}\n{item.get('text', '')}")
                reference = item.get("reference")
                if reference:
                    parts.append(f"Reference: {reference}")
                    references.append({"label": str(reference), "type": "knowledge"})
            fallback_context = "\n\n".join(parts)
            if has_enough_context(fallback_context):
                context = fallback_context
                related = []
                topic = matches[0].get("topic") or topic

    return {
        "context": context,
        "related": related,
        "topic": topic,
        "references": references,
        "reference_text": result.get("reference") or "",
    }
