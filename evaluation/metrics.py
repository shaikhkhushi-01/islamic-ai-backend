"""Small, dependency-free retrieval metrics for labelled offline evaluation.

Input records are JSON Lines. Each record has:
{"id":"case-001","expected_source_ids":["QURAN:2:183"],"retrieved_source_ids":["QURAN:2:183","KB:fasting"],"should_abstain":false,"did_abstain":false}

Do not publish aggregate metrics until labels are reviewed and the test split is frozen.
"""
import json
import math
import sys
from pathlib import Path


def recall_at_k(expected, retrieved, k):
    expected, retrieved = set(expected), retrieved[:k]
    if not expected:
        return None
    return len(expected.intersection(retrieved)) / len(expected)


def reciprocal_rank(expected, retrieved):
    expected = set(expected)
    for rank, source_id in enumerate(retrieved, start=1):
        if source_id in expected:
            return 1.0 / rank
    return 0.0 if expected else None


def ndcg_at_k(expected, retrieved, k):
    expected = set(expected)
    if not expected:
        return None
    dcg = sum(
        (1.0 / math.log2(rank + 1))
        for rank, source_id in enumerate(retrieved[:k], start=1)
        if source_id in expected
    )
    ideal_hits = min(len(expected), k)
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return dcg / idcg if idcg else 0.0


def evaluate(records, k=5):
    retrieval_rows = [
        row for row in records if row.get("expected_source_ids")
    ]
    abstention_rows = [
        row for row in records if "should_abstain" in row and "did_abstain" in row
    ]
    metrics = {"examples": len(records), "retrieval_examples": len(retrieval_rows)}
    for name, fn in (
        ("recall_at_k", lambda r: recall_at_k(r["expected_source_ids"], r.get("retrieved_source_ids", []), k)),
        ("mrr", lambda r: reciprocal_rank(r["expected_source_ids"], r.get("retrieved_source_ids", []))),
        ("ndcg_at_k", lambda r: ndcg_at_k(r["expected_source_ids"], r.get("retrieved_source_ids", []), k)),
    ):
        values = [fn(row) for row in retrieval_rows]
        values = [value for value in values if value is not None]
        metrics[name] = round(sum(values) / len(values), 4) if values else None

    if abstention_rows:
        correct = sum(
            bool(row["should_abstain"]) == bool(row["did_abstain"])
            for row in abstention_rows
        )
        metrics["abstention_accuracy"] = round(correct / len(abstention_rows), 4)
        metrics["abstention_examples"] = len(abstention_rows)
    else:
        metrics["abstention_accuracy"] = None
        metrics["abstention_examples"] = 0
    return metrics


def load_jsonl(path):
    records = []
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
    return records


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python evaluation/metrics.py evaluation/results.jsonl")
    print(json.dumps(evaluate(load_jsonl(sys.argv[1])), indent=2))
