"""Shared normalization and relevance scoring for the lexical retrieval baseline.

This module deliberately does not claim semantic/embedding retrieval. It normalizes
common Islamic terms and scores lexical evidence so weak fuzzy matches can abstain.
"""
import re
import unicodedata
from rapidfuzz import fuzz


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "can", "could", "did", "do",
    "does", "for", "from", "how", "in", "is", "it", "me", "my", "of", "on",
    "or", "our", "please", "should", "tell", "that", "the", "their", "them",
    "there", "these", "this", "to", "was", "what", "when", "where", "which",
    "who", "why", "will", "with", "would", "you", "your", "about", "explain",
    "meaning", "importance", "benefits", "benefit", "islam", "islamic",
    "believers", "muslims", "seeking", "purpose", "times", "day", "deal", "treat", "treating", "others", "other", "should", "say", "quran", "teach", "teaches", "teaching", "teachings", "towards", "people", "being", "mention", "main",
}

ALIASES = {
    "kind": "kindness",
    "kindly": "kindness",
    "salah": "prayer",
    "namaz": "prayer",
    "salat": "prayer",
    "prayers": "prayer",
    "pray": "prayer",
    "praying": "prayer",
    "roza": "fasting",
    "sawm": "fasting",
    "fast": "fasting",
    "charities": "charity",
    "help": "charity",
    "helps": "charity",
    "helping": "charity",
    "helped": "charity",
    "donation": "charity",
    "donations": "charity",
    "donate": "charity",
    "donating": "charity",
    "give": "charity",
    "gives": "charity",
    "giving": "charity",
    "spend": "charity",
    "spending": "charity",
    "alms": "charity",
    "poor": "needy",
    "poverty": "needy",
    "needy": "needy",
    "need": "needy",
    "needs": "needy",
    "sadaqah": "charity",
    "sadqa": "charity",
    "repentance": "forgiveness",
    "tawbah": "forgiveness",
    "tauba": "forgiveness",
    "sins": "forgiveness",
    "sin": "forgiveness",
    "forgive": "forgiveness",
    "forgives": "forgiveness",
    "forgiven": "forgiveness",
    "zakat": "zakat",
    "zakah": "zakat",
    "wudu": "ablution",
    "wuzu": "ablution",
    "ramazan": "ramadan",
    "ramzan": "fasting",
    "ramadan": "fasting",
    "trusting": "trust",
    "trusted": "trust",
    "sabr": "patience",
    "patient": "patience",
    "shukr": "gratitude",
    "rahmah": "mercy",
    "rahma": "mercy",
    "tawakkul": "trust",
    "sadqah": "charity",
    "ilm": "knowledge",
    "adl": "justice",
    "fair": "justice",
    "fairly": "justice",
    "fairness": "justice",
    "equally": "justice",
    "equality": "justice",
    "walidain": "parents",
    "birr": "righteousness",
    "akhlaq": "character",
    "taqwa": "piety",
    "dhikr": "remembrance",
    "zikr": "remembrance",
    "dua": "supplication",
    "duaa": "supplication",
    "qiyamah": "judgment",
    "akhirah": "afterlife",
    "صبر": "patience",
    "شكر": "gratitude",
    "رحمة": "mercy",
    "رحمه": "mercy",
    "صدقة": "charity",
    "صدقہ": "charity",
    "زكاة": "zakat",
    "زکوٰۃ": "zakat",
    "علم": "knowledge",
    "عدل": "justice",
    "والدين": "parents",
    "والدین": "parents",
    "نماز": "prayer",
    "صلاة": "prayer",
    "صوم": "fasting",
    "روزہ": "fasting",
    "تقوى": "piety",
    "تقوی": "piety",
    "دعاء": "supplication",
    "دعا": "supplication",
}


def normalize_text(value):
    value = unicodedata.normalize("NFKC", value or "").lower()
    value = "".join(char for char in value if unicodedata.category(char) != "Mn")
    value = value.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي"}))
    # Treat common Qur'an spellings as the same search token.
    value = re.sub(r"qur['’]?an", "quran", value)
    value = re.sub(r"[^\w\s]", " ", value, flags=re.UNICODE)
    return " ".join(value.split())


def tokenize(value, remove_stopwords=True):
    words = normalize_text(value).split()
    normalized = [ALIASES.get(word, word) for word in words]
    if remove_stopwords:
        normalized = [word for word in normalized if word not in STOPWORDS]
    return normalized


def relevance_score(query, candidate):
    """Return (score 0..100, query-token coverage 0..1)."""
    query_tokens = set(tokenize(query))
    candidate_tokens = set(tokenize(candidate, remove_stopwords=False))
    if not query_tokens or not candidate_tokens:
        return 0.0, 0.0

    matched = set()
    for token in query_tokens:
        if token in candidate_tokens:
            matched.add(token)
            continue
        # Permit small spelling variations without allowing broad substring hits.
        if any(fuzz.ratio(token, other) >= 88 for other in candidate_tokens):
            matched.add(token)

    coverage = len(matched) / len(query_tokens)
    if not matched:
        return 0.0, 0.0

    query_text = " ".join(sorted(query_tokens))
    candidate_text = " ".join(sorted(candidate_tokens))
    fuzzy = fuzz.token_set_ratio(query_text, candidate_text)
    score = (coverage * 80.0) + (fuzzy * 0.20)
    return round(score, 2), round(coverage, 3)
