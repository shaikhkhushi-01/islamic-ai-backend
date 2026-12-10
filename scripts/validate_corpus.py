"""Read-only structural and provenance validator for the repository's starter corpus.

This tool never edits source JSON. It reports hard structural errors separately
from review warnings (e.g. missing Arabic text or grading metadata).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

SURAH_AYAH_COUNTS = [
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128,
    111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73,
    54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60,
    49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52,
    44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19,
    26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3,
    6, 3, 5, 4, 5, 6,
]

QURAN_REQUIRED = ("surah", "surah_number", "ayah", "topic", "text", "reference", "source_url", "text_type")
HADITH_REQUIRED = ("topic", "book", "number", "text", "reference", "source_url", "text_type")
ALLOWED_TEXT_TYPES = {"verbatim_translation", "translation", "paraphrase", "summary", "excerpt_or_paraphrase", "commentary"}
QURAN_REF = re.compile(r"^Qur['’]an\\s+(\\d{1,3}):(\\d{1,3})$")
HADITH_REF = re.compile(r"^(.+?)\\s+(\\d+)$")


def _load(path: Path, label: str, errors: list, warnings: list):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{label}: file not found: {path}")
        return []
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: invalid UTF-8 JSON: {exc}")
        return []
    if not isinstance(data, list):
        errors.append(f"{label}: root must be a JSON array")
        return []
    for i, record in enumerate(data):
        if not isinstance(record, dict):
            errors.append(f"{label}[{i}]: record must be an object")
    return [r for r in data if isinstance(r, dict)]


def _check_url(url, label, errors):
    if not isinstance(url, str) or not url.strip():
        errors.append(f"{label}: source_url is empty")
        return
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        errors.append(f"{label}: source_url must be an absolute HTTPS URL")


def validate_records(quran_records, hadith_records):
    errors, warnings = [], []
    topics = Counter()
    quran_ids, hadith_ids = set(), set()

    for i, record in enumerate(quran_records):
        label = f"quran[{i}]"
        for field in QURAN_REQUIRED:
            if record.get(field) in (None, ""):
                errors.append(f"{label}: missing required field '{field}'")
        topic = record.get("topic")
        if topic:
            topics[str(topic).strip().lower()] += 1
        surah, ayah = record.get("surah_number"), record.get("ayah")
        if not isinstance(surah, int) or not 1 <= surah <= 114:
            errors.append(f"{label}: surah_number must be an integer from 1 to 114")
        elif not isinstance(ayah, int) or not 1 <= ayah <= SURAH_AYAH_COUNTS[surah - 1]:
            errors.append(f"{label}: ayah is outside the valid range for surah {surah}")
        else:
            key = (surah, ayah)
            if key in quran_ids:
                errors.append(f"{label}: duplicate Quran locator {surah}:{ayah}")
            quran_ids.add(key)
        ref = record.get("reference", "")
        match = QURAN_REF.fullmatch(ref) if isinstance(ref, str) else None
        if not match:
            errors.append(f"{label}: reference must use Qur'an <surah>:<ayah> format")
        elif isinstance(surah, int) and isinstance(ayah, int) and (int(match.group(1)), int(match.group(2))) != (surah, ayah):
            errors.append(f"{label}: reference does not match surah_number/ayah")
        if record.get("text_type") not in ALLOWED_TEXT_TYPES:
            errors.append(f"{label}: unsupported or missing text_type")
        if not record.get("translation_attribution") or "not recorded" in str(record.get("translation_attribution", "")).lower():
            warnings.append(f"{label}: translator/author attribution is missing or unresolved")
        if not record.get("text_ar") and not record.get("arabic_text"):
            warnings.append(f"{label}: Arabic source text is not present")
        _check_url(record.get("source_url"), label, errors)

    for i, record in enumerate(hadith_records):
        label = f"hadith[{i}]"
        for field in HADITH_REQUIRED:
            if record.get(field) in (None, ""):
                errors.append(f"{label}: missing required field '{field}'")
        topic = record.get("topic")
        if topic:
            topics[str(topic).strip().lower()] += 1
        collection, number = record.get("book"), str(record.get("number", "")).strip()
        if collection and number:
            key = (str(collection).strip().lower(), number)
            if key in hadith_ids:
                errors.append(f"{label}: duplicate hadith locator {collection} {number}")
            hadith_ids.add(key)
            ref = record.get("reference", "")
            match = HADITH_REF.fullmatch(ref) if isinstance(ref, str) else None
            if not match or match.group(1).strip().lower() != str(collection).strip().lower() or match.group(2) != number:
                errors.append(f"{label}: reference does not match collection and number")
        if record.get("text_type") not in ALLOWED_TEXT_TYPES:
            errors.append(f"{label}: unsupported or missing text_type")
        if record.get("text_type") in {"paraphrase", "summary", "excerpt_or_paraphrase"} and not record.get("wording_status"):
            warnings.append(f"{label}: paraphrase/summary lacks explicit wording_status")
        if not record.get("text_ar") and not record.get("arabic_text"):
            warnings.append(f"{label}: Arabic matn is not present")
        if not record.get("grading") and not record.get("hadith_grade"):
            warnings.append(f"{label}: hadith grading and grading authority are not recorded")
        if not record.get("translator") and not record.get("translation_attribution"):
            warnings.append(f"{label}: translation attribution is not recorded")
        _check_url(record.get("source_url"), label, errors)

    return {
        "summary": {
            "quran_records": len(quran_records),
            "hadith_records": len(hadith_records),
            "total_records": len(quran_records) + len(hadith_records),
            "unique_quran_locators": len(quran_ids),
            "unique_hadith_locators": len(hadith_ids),
            "topic_counts": dict(sorted(topics.items())),
            "error_count": len(errors),
            "warning_count": len(warnings),
        },
        "errors": errors,
        "warnings": warnings,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quran", default="data/quran.json")
    parser.add_argument("--hadith", default="data/hadith.json")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args(argv)
    errors = []
    warnings = []
    quran = _load(Path(args.quran), "Quran", errors, warnings)
    hadith = _load(Path(args.hadith), "Hadith", errors, warnings)
    report = validate_records(quran, hadith)
    report["errors"] = errors + report["errors"]
    report["warnings"] = warnings + report["warnings"]
    report["summary"]["error_count"] = len(report["errors"])
    report["summary"]["warning_count"] = len(report["warnings"])
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("Corpus validation summary")
        for key, value in report["summary"].items():
            print(f"- {key}: {value}")
        for title, items in (("ERRORS", report["errors"]), ("WARNINGS", report["warnings"])):
            print(f"\\n{title} ({len(items)})")
            for item in items:
                print(f"- {item}")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
