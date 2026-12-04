from services.query_service import normalize_query_tokens


def keyword_score(query: str, topic: str) -> float:
    query_tokens = normalize_query_tokens(query)
    topic_tokens = normalize_query_tokens(topic)
    if not query_tokens or not topic_tokens:
        return 0.0
    overlap = len(query_tokens.intersection(topic_tokens))
    coverage = overlap / len(query_tokens)
    precision = overlap / len(topic_tokens)
    return round((coverage * 70.0) + (precision * 30.0), 2)


def rank_results(query, results, min_score=35.0):
    """Return relevant topic records in the legacy list-of-dicts shape."""
    ranked = []
    for item in results:
        score = keyword_score(query, item.get("topic", ""))
        if score >= min_score:
            ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for score, item in ranked]
