from services.text_matching import relevance_score

MIN_TOPIC_SCORE = 55.0
MIN_TOPIC_COVERAGE = 0.5


def _expanded_query(query: str):
    value = (query or "").lower()
    concepts = []
    if any(term in value for term in ("pray", "prayer", "salah", "salat", "namaz")):
        concepts.append("prayer salah worship")
    if any(term in value for term in ("fast", "fasting", "ramadan", "ramazan", "roza", "sawm")):
        concepts.append("fasting Ramadan taqwa")
    if any(term in value for term in ("charity", "donate", "donation", "sadaqah", "zakat")):
        concepts.append("charity giving zakat")
    return " ".join([query or "", *concepts])


def keyword_score(query: str, topic: str):
    score, coverage = relevance_score(_expanded_query(query), topic)
    if coverage < MIN_TOPIC_COVERAGE:
        return 0
    return int(score)


def _record_score(query: str, item: dict):
    """Rank the full evidence record, with explicit concept expansion."""
    query = _expanded_query(query)
    topic = item.get("topic") or ""
    body = " ".join(str(item.get(field) or "") for field in
                    ("content", "detailed", "detailed_content", "reference"))
    topic_score, topic_coverage = relevance_score(query, topic)
    body_score, body_coverage = relevance_score(query, body)
    if topic_coverage >= MIN_TOPIC_COVERAGE and topic_score >= MIN_TOPIC_SCORE:
        return topic_score
    if body_coverage < MIN_TOPIC_COVERAGE or body_score < MIN_TOPIC_SCORE:
        return 0
    return body_score


def rank_results(query, results):
    ranked = []
    for item in results:
        score = _record_score(query, item)
        if score >= MIN_TOPIC_SCORE:
            ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked]
