import json

import pytest

from evaluation.compare_runs import compare


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def gold_row():
    return {
        "id": "en-one", "question": "q", "language": "en", "script": "Latn",
        "query_type": "quran", "expected_source_ids": ["Q:1"], "acceptable_source_ids": [],
        "should_abstain": False, "required_claims": [], "prohibited_claims": [],
        "ambiguity_notes": "", "review_status": "approved", "reviewer_ids": ["reviewer-a"],
    }


def result_row():
    return {"id": "en-one", "language": "en", "expected_source_ids": ["Q:1"],
            "retrieved_source_ids": ["Q:1"], "should_abstain": False, "did_abstain": False}


def test_compare_reports_overall_and_language_slices(tmp_path):
    benchmark = tmp_path / "gold.jsonl"
    results = tmp_path / "lexical.jsonl"
    write_jsonl(benchmark, [gold_row()])
    write_jsonl(results, [result_row()])
    report = compare(benchmark, [results])
    assert report["approved_examples"] == 1
    assert report["systems"]["lexical"]["overall"]["recall_at_k"] == 1.0
    assert report["systems"]["lexical"]["by_language"]["en"]["mrr"] == 1.0


def test_compare_refuses_pending_benchmark(tmp_path):
    benchmark = tmp_path / "pending.jsonl"
    results = tmp_path / "results.jsonl"
    row = gold_row()
    row["review_status"] = "pending"
    row["expected_source_ids"] = []
    write_jsonl(benchmark, [row])
    write_jsonl(results, [result_row()])
    with pytest.raises(ValueError, match="No approved"):
        compare(benchmark, [results])


def test_compare_requires_identical_ids(tmp_path):
    benchmark = tmp_path / "gold.jsonl"
    results = tmp_path / "results.jsonl"
    write_jsonl(benchmark, [gold_row()])
    row = result_row()
    row["id"] = "wrong-id"
    write_jsonl(results, [row])
    with pytest.raises(ValueError, match="result IDs must exactly match"):
        compare(benchmark, [results])
