"""Dependency-free retrieval evaluation metrics for the research benchmark.

Inputs are ranked source IDs and reviewer-approved relevance grades. These
metrics evaluate retrieval only; they do not establish religious correctness.
"""
from math import log2


def recall_at_k(ranked_ids, relevant_ids, k):
    relevant = set(relevant_ids)
    if not relevant:
        return 0.0
    return len(set(ranked_ids[:k]) & relevant) / len(relevant)


def precision_at_k(ranked_ids, relevant_ids, k):
    if k <= 0:
        raise ValueError("k must be positive")
    relevant = set(relevant_ids)
    return sum(item in relevant for item in ranked_ids[:k]) / k


def reciprocal_rank(ranked_ids, relevant_ids):
    relevant = set(relevant_ids)
    for rank, item in enumerate(ranked_ids, start=1):
        if item in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(ranked_ids, relevance_grades, k):
    """Compute nDCG using integer/float graded relevance by source ID."""
    def dcg(items):
        return sum(
            (2 ** float(relevance_grades.get(item, 0)) - 1) / log2(rank + 1)
            for rank, item in enumerate(items[:k], start=1)
        )

    ideal = sorted(relevance_grades, key=lambda item: relevance_grades[item], reverse=True)
    ideal_dcg = dcg(ideal)
    return dcg(ranked_ids) / ideal_dcg if ideal_dcg else 0.0


def abstention_counts(predictions):
    """Return confusion counts; each row has should_abstain and did_abstain."""
    counts = {"true_abstain": 0, "false_abstain": 0, "missed_abstain": 0, "correct_answer": 0}
    for row in predictions:
        expected = bool(row["should_abstain"])
        actual = bool(row["did_abstain"])
        if expected and actual:
            counts["true_abstain"] += 1
        elif not expected and actual:
            counts["false_abstain"] += 1
        elif expected and not actual:
            counts["missed_abstain"] += 1
        else:
            counts["correct_answer"] += 1
    return counts
