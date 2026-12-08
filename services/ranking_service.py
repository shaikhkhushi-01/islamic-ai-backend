from services.text_matching import relevance_score

MIN_TOPIC_SCORE = 55.0
MIN_TOPIC_COVERAGE = 0.5


def _concept_queries(query: str):
    value = (query or "").lower()
    concepts = []
    if any(term in value for term in ("pray", "prayer", "salah", "salat", "namaz")):
        concepts.append("prayer salah worship appointed times")
    if any(term in value for term in ("fast", "fasting", "ramadan", "ramazan", "roza", "sawm")):
        concepts.append("fasting Ramadan taqwa self-restraint")
    if any(term in value for term in ("charity", "donate", "donation", "sadaqah", "zakat")):
        concepts.append("charity giving zakat sadaqah")
    return [query or "", *concepts]


def keyword_score(query: str, topic: str):
    scores = [relevance_score(candidate, topic) for candidate in _concept_queries(query)]
    best_score, best_coverage = max(scores, key=lambda pair: pair[0])
    if best_coverage < MIN_TOPIC_COVERAGE:
        return 0
    return int(best_score)


def _record_score(query: str, item: dict):
    """Rank full evidence against original wording and separate concept expansions."""
    topic = item.get("topic") or ""
    body = " ".join(str(item.get(field) or "") for field in
                    ("content", "detailed", "detailed_content", "reference"))
    scores = []
    for candidate in _concept_queries(query):
        topic_score, topic_coverage = relevance_score(candidate, topic)
        body_score, body_coverage = relevance_score(candidate, body)
        if topic_coverage >= MIN_TOPIC_COVERAGE and topic_score >= MIN_TOPIC_SCORE:
            scores.append(topic_score)
        if body_coverage >= MIN_TOPIC_COVERAGE and body_score >= MIN_TOPIC_SCORE:
            scores.append(body_score)
    return max(scores, default=0)


def rank_results(query, results):
    ranked = []
    for item in results:
        score = _record_score(query, item)
        if score >= MIN_TOPIC_SCORE:
            ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked]
