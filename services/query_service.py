import re

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "what", "why", "how", "when", "where", "who", "which", "can", "could",
    "would", "should", "i", "we", "you", "me", "my", "our", "in", "on",
    "at", "to", "of", "for", "and", "or", "about", "please", "tell", "explain",
    "ka", "ki", "ke", "hai", "hain", "mein", "se", "kya", "kyun", "kaise",
    "ko", "aur", "ye", "woh", "jata", "jati", "jaata", "jaati"
}

# Canonical English terms are appended rather than replacing the user's words.
# This keeps the original wording available for language-aware answer generation.
ALIASES = {
    "salah": "prayer",
    "namaz": "prayer",
    "roza": "fasting sawm",
    "sawm": "fasting",
    "ramzan": "ramadan",
    "ramadan": "fasting",
    "dua": "supplication",
    "maafi": "forgiveness repentance tawbah",
    "maaf": "forgiveness repentance tawbah",
    "tauba": "repentance tawbah",
    "tawbah": "repentance",
    "sadqa": "charity sadaqah",
    "sadaqah": "charity",
    "khairat": "charity",
    "charity": "sadaqah zakat",
    "zakat": "charity",
    "wazu": "wudu",
    "wudhu": "wudu",
    "gunah": "sin",
    "jannat": "jannah",
    "jahannum": "jahannam",
    "makkah": "mecca",
    "madina": "medina",
    "rasool": "prophet muhammad",
    "prarthana": "prayer",
}

def normalize_query_tokens(query: str):
    normalized = re.sub(r"[^\w\s]", " ", str(query or "").lower())
    tokens = {
        token for token in normalized.split()
        if len(token) > 1 and token not in STOP_WORDS
    }
    expanded = set(tokens)
    for token in list(tokens):
        expanded.update(ALIASES.get(token, "").split())
    return expanded or set(normalized.split())


def rewrite_query(query: str):
    original = str(query or "").strip()
    normalized = re.sub(r"[^\w\s]", " ", original.lower())
    tokens = normalized.split()
    additions = []
    for token in tokens:
        additions.extend(ALIASES.get(token, "").split())

    # Phrase-level expansions cover common questions where the topic word
    # itself may not be present (e.g. "how do I ask Allah for forgiveness?").
    phrase_expansions = (
        (r"\bhow\s+(do|can)\s+i\s+ask\s+allah\s+for\s+forgiveness\b",
         "repentance tawbah forgiveness"),
        (r"\ballah\s+se\s+maafi\s+kaise\s+maange\b",
         "forgiveness repentance tawbah"),
        (r"\b(why|what is the purpose of)\s+(we\s+)?fasting\b",
         "fasting sawm ramadan purpose"),
        (r"\broza\s+kyun\s+(rakha|rakhte)\s+jata\s+hai\b",
         "fasting sawm ramadan purpose"),
        (r"\b(charity|sadaqah)\b",
         "charity sadaqah zakat helping poor"),
    )
    for pattern, expansion in phrase_expansions:
        if re.search(pattern, normalized):
            additions.extend(expansion.split())

    # Preserve the original question and append canonical search terms.
    return " ".join([original] + list(dict.fromkeys(additions))).strip()
