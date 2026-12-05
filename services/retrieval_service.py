from services.search_service import search_database
from rag_engine import semantic_search


def retrieve_context(user_msg, session_id):
    # Prefer a confident direct topic match. Mixing it with global semantic
    # results was adding unrelated topics to otherwise correct answers.
    result = search_database(user_msg, session_id)
    if result and result.get("topic") and result.get("text"):
        return {
            "context": result["text"],
            "related": result.get("related", []),
            "topic": result["topic"],
        }

    semantic = semantic_search(user_msg)
    if not semantic:
        return {"context": "", "related": [], "topic": None}

    parts = []
    for item in semantic:
        item_topic = item.get("topic", "")
        item_text = item.get("text", "")
        if item_text:
            parts.append(f"Topic: {item_topic}\n{item_text}")

    return {
        "context": "\n\n".join(parts),
        "related": [],
        "topic": semantic[0].get("topic") if semantic else None,
    }
