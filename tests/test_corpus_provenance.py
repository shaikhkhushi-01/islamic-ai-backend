"""Structural provenance checks for the curated scripture corpus.

These checks validate metadata shape and traceability only. They do not
authenticate translations, Hadith chains, editions, or scholarly meanings.
"""
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def load_records(filename):
    with (ROOT / "data" / filename).open(encoding="utf-8") as handle:
        records = json.load(handle)
    assert isinstance(records, list)
    assert records
    return records


@pytest.mark.parametrize(
    ("filename", "required_fields", "allowed_hosts"),
    [
        ("quran.json", ("reference", "source_url", "text", "text_type", "translation_attribution"), {"quran.com"}),
        ("hadith.json", ("reference", "source_url", "text", "text_type", "wording_status", "book", "number"), {"sunnah.com"}),
    ],
)
def test_corpus_records_have_traceable_provenance(filename, required_fields, allowed_hosts):
    from urllib.parse import urlparse

    records = load_records(filename)
    references = set()

    for index, record in enumerate(records):
        for field in required_fields:
            assert record.get(field), f"{filename}[{index}] missing {field}"

        reference = record["reference"].strip()
        assert reference not in references, f"Duplicate reference: {reference}"
        references.add(reference)

        parsed = urlparse(record["source_url"])
        assert parsed.scheme == "https", f"{reference}: source URL must use HTTPS"
        assert parsed.hostname in allowed_hosts, f"{reference}: unexpected source host {parsed.hostname}"
        assert record["text_type"] in {"paraphrase", "excerpt_or_paraphrase", "translation", "quotation"}

        if filename == "quran.json":
            attribution = record["translation_attribution"].lower()
            assert attribution.strip(), f"{reference}: attribution must not be empty"
        else:
            wording = record["wording_status"].lower()
            assert any(term in wording for term in ("paraphrase", "summary", "quotation", "translation")), (
                f"{reference}: wording status must be explicit"
            )


def test_corpus_has_no_empty_or_whitespace_only_answer_text():
    for filename in ("quran.json", "hadith.json"):
        for index, record in enumerate(load_records(filename)):
            assert isinstance(record.get("text"), str) and record["text"].strip(), (
                f"{filename}[{index}] has empty text"
            )
