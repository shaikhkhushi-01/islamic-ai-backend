import json

import pytest

from evaluation.benchmark_runner import evaluate, load_benchmark


def test_load_and_evaluate_reviewer_labelled_jsonl(tmp_path):
    path = tmp_path / "benchmark.jsonl"
    rows = [
        {
            "query_id": "q1",
            "expected_source_ids": ["Q17:23"],
            "ranked_source_ids": ["Q17:23", "Q17:24"],
            "should_abstain": False,
            "did_abstain": False,
        },
        {
            "query_id": "q2",
            "expected_source_ids": [],
            "ranked_source_ids": [],
            "should_abstain": True,
            "did_abstain": True,
        },
    ]
    path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    loaded = load_benchmark(path)
    report = evaluate(loaded, k=2)
    assert report["total_queries"] == 2
    assert report["retrieval"]["recall_at_k"] == pytest.approx(1.0)
    assert report["retrieval"]["mrr"] == pytest.approx(1.0)
    assert report["abstention"]["true_abstain"] == 1
    assert "do not establish" in report["warning"]


def test_loader_rejects_missing_fields_and_duplicate_ids(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text('{"query_id":"q1"}', encoding="utf-8")
    with pytest.raises(ValueError, match="missing fields"):
        load_benchmark(path)

    row = {
        "query_id": "q1",
        "expected_source_ids": [],
        "ranked_source_ids": [],
        "should_abstain": True,
        "did_abstain": True,
    }
    path.write_text("\n".join([json.dumps(row), json.dumps(row)]), encoding="utf-8")
    with pytest.raises(ValueError, match="unique"):
        load_benchmark(path)


def test_evaluate_rejects_empty_rows():
    with pytest.raises(ValueError, match="empty benchmark"):
        evaluate([])
