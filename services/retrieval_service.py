from services.search_service import search_database
from rag_engine import semantic_search


_TOPIC_CONCEPTS = {
    "prayer": ("pray", "prayer", "salah", "salat", "namaz"),
    "fasting": ("fast", "fasting", "ramadan", "ramazan", "roza", "sawm"),
    "charity": ("charity", "donate", "donation", "sadaqah", "zakat"),
}


def _concept_query(query):
    value = (query or "").lower()
    if any(term in value for term in _TOPIC_CONCEPTS["prayer"]):
        return "prayer salah worship appointed times"
    if any(term in value for term in _TOPIC_CONCEPTS["fasting"]):
        return "fasting Ramadan taqwa self-restraint"
    if any(term in value for term in _TOPIC_CONCEPTS["charity"]):
        return "charity giving zakat sadaqah"
    return ""


def _is_intentions_hadith_query(query):
    value = (query or "").lower()
    asks_about_hadith = any(term in value for term in ("hadith", "hadeeth", "narration", "prophetic report"))
    asks_about_intention = any(term in value for term in ("intention", "intentions", "niyyah", "niyah"))
    return asks_about_hadith and asks_about_intention


def _topic_matches(item, concept):
    topic = str(item.get("topic") or "").lower()
    aliases = _TOPIC_CONCEPTS.get(concept, ())
    return bool(topic) and any(alias in topic for alias in aliases)


def retrieve_context(user_msg, session_id, is_follow_up=False):
    """Return substantive context with references scoped to the selected topic."""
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
        # A known Hadith-intentions query must not be answered from a vaguely
        # similar knowledge-base topic. Until a reviewed Hadith record exists,
        # abstain rather than attach unrelated charity/prayer material.
        if _is_intentions_hadith_query(user_msg):
            return {
                "context": "",
                "related": [],
                "topic": None,
                "references": [],
                "reference_text": "",
            }

        concept_query = _concept_query(user_msg)
        if concept_query:
            concept = next(
                key for key, aliases in _TOPIC_CONCEPTS.items()
                if any(alias in user_msg.lower() for alias in aliases)
            )
            matches = [
                item for item in (semantic_search(concept_query) or [])
                if _topic_matches(item, concept)
            ]
        else:
            matches = semantic_search(user_msg) or []

        if matches:
            parts = []
            scoped_references = []
            for item in matches:
                label = item.get("topic") or "Knowledge base"
                parts.append(f"Topic: {label}\n{item.get('text', '')}")
                reference = item.get("reference")
                if reference:
                    parts.append(f"Reference: {reference}")
                    scoped_references.append({"label": str(reference), "type": "knowledge"})
            fallback_context = "\n\n".join(parts)
            if has_enough_context(fallback_context):
                context = fallback_context
                references.extend(scoped_references)
                related = []
                topic = matches[0].get("topic") or topic

    return {
        "context": context,
        "related": related,
        "topic": topic,
        "references": references,
        "reference_text": result.get("reference") or "",
    }
