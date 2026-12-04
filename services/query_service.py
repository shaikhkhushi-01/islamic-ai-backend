import re

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "what", "why", "how", "when", "where", "who", "which", "can", "could",
    "would", "should", "i", "we", "you", "me", "my", "our", "in", "on",
    "at", "to", "of", "for", "and", "or", "about", "please", "tell", "explain"
}


def normalize_query_tokens(query: str):
    normalized = re.sub(r"[^\w\s]", " ", str(query or "").lower())
    tokens = {token for token in normalized.split() if len(token) > 1 and token not in STOP_WORDS}
    return tokens or set(normalized.split())


def rewrite_query(query: str):
    query = query.lower().strip()
    replacements = {
        "namaz ka tareeqa": "how to pray",
        "roza kaise rakhe": "how to fast",
        "namaz": "prayer",
        "roza": "fasting",
        "dua": "supplication",
        "gunah": "sin",
        "jannat": "jannah",
        "jahannum": "jahannam",
        "makkah": "mecca",
        "madina": "medina",
        "rasool": "prophet muhammad",
        "wazu": "wudu",
        "prarthana": "prayer",
    }
    # Replace longer phrases first so phrase mappings are not pre-empted.
    for old, new in sorted(replacements.items(), key=lambda item: len(item[0]), reverse=True):
        query = re.sub(rf"\b{re.escape(old)}\b", new, query)
    return query
