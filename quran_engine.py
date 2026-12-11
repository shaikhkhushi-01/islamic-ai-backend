"""Metadata-aware lookup over the project's small local Quran excerpt dataset.

Matching is lexical/fuzzy and is not a substitute for a full Quran search index.
"""
import json
from pathlib import Path

from services.text_matching import relevance_score


_DATA_PATH = Path(__file__).resolve().parent / "data" / "quran.json"
with _DATA_PATH.open(encoding="utf-8") as _file:
    quran = json.load(_file)


def _focused_query(query):
    """Remove conversational noise for well-known Qur'an topic searches."""
    value = (query or "").lower()
    if any(term in value for term in ("fast", "fasting", "ramadan", "ramazan", "roza", "sawm")):
        return "fasting"
    if any(term in value for term in ("pray", "prayer", "salah", "salat", "namaz")):
        return "prayer"
    if any(term in value for term in ("charity", "donate", "donation", "sadaqah", "zakat")):
        return "charity"
    return query


def search_quran(query, limit=5):
    """Return only records with meaningful evidence for the focused topic query."""
    if not isinstance(query, str) or not query.strip():
        return []

    focused = _focused_query(query)
    query_lower = query.lower()
    prayer_query = any(
        term in query_lower for term in ("pray", "prayer", "salah", "salat", "namaz")
    )
    # The current excerpt corpus includes unrelated records whose summaries
    # happen to mention prayer. Keep Salah answers within explicitly tagged
    # prayer records until a broader, reviewed topical index exists.
    results = []
    for verse in quran:
        if prayer_query and str(verse.get("topic", "")).lower() != "prayer":
            continue
        candidate = " ".join(
            str(verse.get(key, ""))
            for key in ("topic", "surah", "surah_number", "ayah", "reference", "text")
        )
        score, coverage = relevance_score(focused, candidate)
        if score < 55 or coverage < 0.5:
            continue

        result = dict(verse)
        result["score"] = score
        result["coverage"] = coverage
        result.setdefault("reference", f"Qur'an {verse.get('surah_number', '')}:{verse.get('ayah', '')}")
        results.append(result)

    results.sort(key=lambda item: (item["score"], item["coverage"]), reverse=True)
    return results[:max(0, limit)]
