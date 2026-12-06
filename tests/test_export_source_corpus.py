import json

import pytest

from scripts.export_source_corpus import export_documents


def write_json(path, rows):
    path.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")


def test_exports_quran_and_hadith_with_stable_ids_and_provenance(tmp_path):
    quran = tmp_path / "quran.json"
    hadith = tmp_path / "hadith.json"
    output = tmp_path / "docs.jsonl"
    write_json(quran, [{
        "surah_number": 2, "ayah": 153, "reference": "Qur'an 2:153",
        "text": "Patience", "source_url": "https://quran.com/2/153",
        "topic": "patience", "text_type": "paraphrase",
        "translation_attribution": "Editorial summary",
    }])
    write_json(hadith, [{
        "book": "Sahih al-Bukhari", "number": "5970",
        "reference": "Sahih al-Bukhari 5970", "text": "Parents",
        "source_url": "https://sunnah.com/bukhari:5970",
        "topic": "parents", "text_type": "paraphrase",
        "wording_status": "Summary, not a direct quotation",
    }])

    assert export_documents(quran, hadith, output) == 2
    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    assert rows[0]["chunk_id"] == "quran:2:153"
    assert rows[1]["chunk_id"] == "hadith:sahih-al-bukhari:5970"
    assert rows[0]["source_url"].endswith("/2/153")
    assert rows[1]["wording_status"] == "Summary, not a direct quotation"


def test_rejects_duplicate_stable_ids(tmp_path):
    quran = tmp_path / "quran.json"
    hadith = tmp_path / "hadith.json"
    write_json(quran, [{
        "surah_number": 2, "ayah": 153, "reference": "Qur'an 2:153", "text": "A"
    }])
    write_json(hadith, [{
        "book": "Sahih al-Bukhari", "number": "5970",
        "reference": "Hadith", "text": "B"
    }])
    # Deliberately create a duplicate Quran ID in a malformed source row.
    write_json(quran, [
        {"surah_number": 2, "ayah": 153, "reference": "Qur'an 2:153", "text": "A"},
        {"surah_number": 2, "ayah": 153, "reference": "Qur'an 2:153 duplicate", "text": "B"},
    ])
    with pytest.raises(ValueError, match="Duplicate chunk_id"):
        export_documents(quran, hadith, tmp_path / "out.jsonl")
