"""Metadata-aware lookup over the project's small local Quran excerpt dataset.

Matching is lexical/fuzzy and is not a substitute for a full Quran search index.
"""
import json
from pathlib import Path

from services.text_matching import relevance_score


_DATA_PATH = Path(__file__).resolve().parent / "data" / "quran.json"
with _DATA_PATH.open(encoding="utf-8") as _file:
    quran = json.load(_file)


def search_quran(query, limit=5):
    """Return only records with meaningful token evidence, ranked by relevance."""
    if not isinstance(query, str) or not query.strip():
        return []

    results = []
    for verse in quran:
        candidate = " ".join(
            str(verse.get(key, ""))
            for key in ("topic", "surah", "surah_number", "ayah", "reference", "text")
        )
        score, coverage = relevance_score(query, candidate)
        if score < 55 or coverage < 0.5:
            continue

        result = dict(verse)
        result["score"] = score
        result["coverage"] = coverage
        result.setdefault("reference", f"Qur'an {verse.get('surah_number', '')}:{verse.get('ayah', '')}")
        results.append(result)

    results.sort(key=lambda item: (item["score"], item["coverage"]), reverse=True)
    return results[:max(0, limit)]
