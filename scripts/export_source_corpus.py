"""Export the curated Quran/Hadith JSON corpora into dense-runner JSONL.

This is a lossless metadata-preserving format adapter, not a corpus expansion,
translation, authenticity check, or benchmark-label generator.
"""
import argparse
import json
import re
from pathlib import Path


def _load_records(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path}: expected a JSON array")
    return data


def export_documents(quran_path, hadith_path, output_path):
    documents = []
    for row in _load_records(quran_path):
        if not isinstance(row, dict):
            raise ValueError("Quran corpus entries must be objects")
        reference = row.get("reference")
        if not reference:
            raise ValueError("Quran entry missing reference")
        chunk_id = f"quran:{row.get('surah_number')}:{row.get('ayah')}"
        documents.append({
            "chunk_id": chunk_id,
            "text": str(row.get("text") or ""),
            "reference": reference,
            "source_url": row.get("source_url"),
            "collection": "quran",
            "topic": row.get("topic"),
            "text_type": row.get("text_type"),
            "translation_attribution": row.get("translation_attribution"),
        })

    for row in _load_records(hadith_path):
        if not isinstance(row, dict):
            raise ValueError("Hadith corpus entries must be objects")
        reference = row.get("reference")
        if not reference:
            raise ValueError("Hadith entry missing reference")
        book_slug = re.sub(r"[^a-z0-9]+", "-", str(row.get("book", "")).lower()).strip("-")
        number = str(row.get("number") or "").strip()
        if not book_slug or not number:
            raise ValueError(f"Hadith entry {reference} requires book and number")
        documents.append({
            "chunk_id": f"hadith:{book_slug}:{number}",
            "text": str(row.get("text") or ""),
            "reference": reference,
            "source_url": row.get("source_url"),
            "collection": "hadith",
            "topic": row.get("topic"),
            "text_type": row.get("text_type"),
            "wording_status": row.get("wording_status"),
        })

    ids = [item["chunk_id"] for item in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk_id found across source corpora")
    if any(not item["text"].strip() for item in documents):
        raise ValueError("Source entries must contain non-empty text")

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in documents),
        encoding="utf-8",
    )
    return len(documents)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quran", default="data/quran.json")
    parser.add_argument("--hadith", default="data/hadith.json")
    parser.add_argument("--output", default="evaluation/source_documents.jsonl")
    args = parser.parse_args()
    count = export_documents(args.quran, args.hadith, args.output)
    print(f"Exported {count} source records to {args.output}")
