import re

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "me", "my", "of",
    "on", "our", "please", "the", "their", "this", "to", "what",
    "when", "where", "which", "who", "why", "with", "you", "your",
    "we", "tell", "explain", "about", "importance"
}

ALIASES = {
    "salah": "prayer",
    "namaz": "prayer",
    "pray": "prayer",
    "praying": "prayer",
    "roza": "fasting",
    "sawm": "fasting",
    "sadaqah": "charity",
    "sadaqa": "charity",
    "zakat": "charity",
    "forgive": "forgiveness",
    "forgiven": "forgiveness",
    "sins": "sin",
    "gunah": "sin",
    "tawbah": "repentance",
    "taubah": "repentance",
    "dua": "supplication",
    "duaa": "supplication",
    "wazu": "wudu",
    "ablution": "wudu",
    "jannah": "paradise",
    "jannat": "paradise",
}


def tokens(text):
    words = re.findall(r"[a-z]+", (text or "").lower())
    normalized = [ALIASES.get(word, word) for word in words]
    return {word for word in normalized if word not in STOPWORDS and len(word) > 1}


def topic_score(query, topic):
    query_terms = tokens(query)
    topic_terms = tokens(topic)
    if not query_terms or not topic_terms:
        return 0
    overlap = query_terms & topic_terms
    if not overlap:
        return 0
    return round(100 * len(overlap) / len(topic_terms))


def text_score(query, text):
    query_terms = tokens(query)
    text_terms = tokens(text)
    if not query_terms or not text_terms:
        return 0
    overlap = query_terms & text_terms
    return round(100 * len(overlap) / len(query_terms))
