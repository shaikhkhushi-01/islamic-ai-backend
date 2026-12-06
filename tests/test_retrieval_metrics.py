import pytest

from evaluation.retrieval_metrics import (
    abstention_counts,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_recall_precision_and_reciprocal_rank():
    ranked = ["Q2", "Q1", "Q3"]
    relevant = {"Q1", "Q3"}
    assert recall_at_k(ranked, relevant, 2) == pytest.approx(0.5)
    assert precision_at_k(ranked, relevant, 2) == pytest.approx(0.5)
    assert reciprocal_rank(ranked, relevant) == pytest.approx(0.5)


def test_metrics_handle_no_relevant_sources():
    assert recall_at_k(["A"], set(), 3) == 0.0
    assert reciprocal_rank(["A"], set()) == 0.0
    assert ndcg_at_k(["A"], {}, 3) == 0.0


def test_ndcg_rewards_better_ranking():
    grades = {"relevant": 2, "partial": 1}
    best = ndcg_at_k(["relevant", "partial"], grades, 2)
    worse = ndcg_at_k(["partial", "relevant"], grades, 2)
    assert best == pytest.approx(1.0)
    assert best > worse


def test_precision_requires_positive_k():
    with pytest.raises(ValueError):
        precision_at_k(["A"], {"A"}, 0)


def test_abstention_confusion_counts():
    rows = [
        {"should_abstain": True, "did_abstain": True},
        {"should_abstain": False, "did_abstain": True},
        {"should_abstain": True, "did_abstain": False},
        {"should_abstain": False, "did_abstain": False},
    ]
    assert abstention_counts(rows) == {
        "true_abstain": 1,
        "false_abstain": 1,
        "missed_abstain": 1,
        "correct_answer": 1,
    }
