"""Run retrieval metrics on a reviewer-labelled JSONL benchmark.

Each input row must contain query_id, expected_source_ids, ranked_source_ids,
and should_abstain/did_abstain. This runner never invents labels or scores.
"""
import json
from pathlib import Path

from evaluation.retrieval_metrics import (
    abstention_counts,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


REQUIRED = {
    "query_id",
    "expected_source_ids",
    "ranked_source_ids",
    "should_abstain",
    "did_abstain",
}


def load_benchmark(path):
    rows = []
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            missing = REQUIRED - row.keys()
            if missing:
                raise ValueError(f"Line {line_number} missing fields: {sorted(missing)}")
            if not isinstance(row["expected_source_ids"], list):
                raise ValueError(f"Line {line_number}: expected_source_ids must be a list")
            if not isinstance(row["ranked_source_ids"], list):
                raise ValueError(f"Line {line_number}: ranked_source_ids must be a list")
            rows.append(row)
    if not rows:
        raise ValueError("Benchmark contains no examples")
    ids = [row["query_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("query_id values must be unique")
    return rows


def evaluate(rows, k=3):
    if not rows:
        raise ValueError("Cannot evaluate an empty benchmark")
    retrieval_rows = [row for row in rows if row["expected_source_ids"]]
    retrieval = {
        "evaluated_queries": len(retrieval_rows),
        "recall_at_k": (
            sum(recall_at_k(r["ranked_source_ids"], r["expected_source_ids"], k) for r in retrieval_rows)
            / len(retrieval_rows) if retrieval_rows else None
        ),
        "precision_at_k": (
            sum(precision_at_k(r["ranked_source_ids"], r["expected_source_ids"], k) for r in retrieval_rows)
            / len(retrieval_rows) if retrieval_rows else None
        ),
        "mrr": (
            sum(reciprocal_rank(r["ranked_source_ids"], r["expected_source_ids"]) for r in retrieval_rows)
            / len(retrieval_rows) if retrieval_rows else None
        ),
        "ndcg_at_k": None,
    }
    # Binary relevance grades are derived only from reviewer-provided expected IDs.
    if retrieval_rows:
        retrieval["ndcg_at_k"] = sum(
            ndcg_at_k(
                row["ranked_source_ids"],
                {source_id: 1 for source_id in row["expected_source_ids"]},
                k,
            )
            for row in retrieval_rows
        ) / len(retrieval_rows)

    return {
        "k": k,
        "total_queries": len(rows),
        "retrieval": retrieval,
        "abstention": abstention_counts(rows),
        "warning": "Metrics reflect supplied labels only; they do not establish answer correctness or scholarly validity.",
    }
