"""Metadata-aware lookup over the project's small local hadith excerpt dataset.

Records are explicitly marked as paraphrases unless a verified translation is
provided. Search scores are retrieval signals, not hadith authenticity grades.
"""
import json
from pathlib import Path

from services.text_matching import relevance_score


_DATA_PATH = Path(__file__).resolve().parent / "data" / "hadith.json"
with _DATA_PATH.open(encoding="utf-8") as _file:
    hadiths = json.load(_file)


def search_hadith(query, limit=5):
    """Return only records with meaningful token evidence, ranked by relevance."""
    if not isinstance(query, str) or not query.strip():
        return []

    results = []
    for hadith in hadiths:
        candidate = " ".join(
            str(hadith.get(key, ""))
            for key in ("topic", "book", "number", "reference", "text", "search_terms")
        )
        score, coverage = relevance_score(query, candidate)
        if score < 55 or coverage < 0.5:
            continue

        result = dict(hadith)
        result["score"] = score
        result["coverage"] = coverage
        result.setdefault(
            "reference",
            f"{hadith.get('book', 'Hadith')} {hadith.get('number', '')}".strip(),
        )
        results.append(result)

    results.sort(key=lambda item: (item["score"], item["coverage"]), reverse=True)
    return results[:max(0, limit)]
