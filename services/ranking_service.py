from services.text_matching import relevance_score


MIN_TOPIC_SCORE = 55.0
MIN_TOPIC_COVERAGE = 0.5


def keyword_score(query: str, topic: str):
    score, coverage = relevance_score(query, topic)
    if coverage < MIN_TOPIC_COVERAGE:
        return 0
    return int(score)


def rank_results(query, results):
    ranked = []
    for item in results:
        score = keyword_score(query, item.get("topic", ""))
        if score >= MIN_TOPIC_SCORE:
            ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked]
