from services.text_matching import relevance_score


# A candidate must match a meaningful share of the user's normalized terms.
# The same threshold is applied to the full knowledge record, not just its
# short topic label.
MIN_TOPIC_SCORE = 55.0
MIN_TOPIC_COVERAGE = 0.5


def keyword_score(query: str, topic: str):
    score, coverage = relevance_score(query, topic)
    if coverage < MIN_TOPIC_COVERAGE:
        return 0
    return int(score)


def _record_score(query: str, item: dict):
    """Score a question against the complete knowledge record.

    Topic-only matching misses natural-language questions (for example,
    "Why do Muslims pray five times a day?" against a record titled "prayer").
    Score the topic, summary, detailed evidence, and references together while
    retaining a coverage gate so one generic shared word cannot select a row.
    """
    topic = item.get("topic") or ""
    body = " ".join(
        str(item.get(field) or "")
        for field in ("content", "detailed", "detailed_content", "reference")
    )
    topic_score, topic_coverage = relevance_score(query, topic)
    body_score, body_coverage = relevance_score(query, body)

    # Exact/strong topic matches remain useful, but rich evidence can now
    # retrieve a record even when its title uses different wording.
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
