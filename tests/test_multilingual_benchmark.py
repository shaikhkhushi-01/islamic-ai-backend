from pathlib import Path

import pytest

from scripts.validate_multilingual_benchmark import load_and_validate


def test_multilingual_seed_is_valid_and_explicitly_unreviewed():
    rows = load_and_validate("evaluation/multilingual_seed.jsonl")
    assert len(rows) == 15
    assert {row["language"] for row in rows} == {"en", "ar", "ur"}
    assert all(row["review_status"] == "pending" for row in rows)
    assert all(not row["expected_source_ids"] for row in rows)


def test_validator_rejects_duplicate_ids(tmp_path):
    path = tmp_path / "duplicate.jsonl"
    row = '{"id":"same","question":"q","language":"en","script":"Latn","query_type":"quran","expected_source_ids":[],"acceptable_source_ids":[],"should_abstain":false,"required_claims":[],"prohibited_claims":[],"ambiguity_notes":"","review_status":"pending","reviewer_ids":[]}'
    path.write_text(row + "\n" + row, encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate id"):
        load_and_validate(path)
