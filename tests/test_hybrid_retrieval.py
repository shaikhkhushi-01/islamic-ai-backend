import pytest

from services.hybrid_retrieval import reciprocal_rank_fusion


def item(chunk_id, topic):
    return {"chunk_id": chunk_id, "topic": topic, "reference": chunk_id}


def test_fusion_promotes_candidates_ranked_by_both_retrievers():
    lexical = [item("A", "patience"), item("B", "parents")]
    dense = [item("B", "parents"), item("C", "charity")]
    result = reciprocal_rank_fusion(lexical, dense, rank_constant=1)
    assert [row["chunk_id"] for row in result] == ["B", "A", "C"]
    assert set(result[0]["retrieval_sources"]) == {"lexical", "dense"}


@pytest.mark.parametrize(
    ("lexical_weight", "dense_weight", "expected_id", "expected_source"),
    [
        (1, 0, "lex", "lexical"),
        (0, 1, "dense", "dense"),
    ],
)
def test_zero_weight_source_is_excluded_from_fused_candidates(
    lexical_weight, dense_weight, expected_id, expected_source
):
    lexical = [item("lex", "lexical result")]
    dense = [item("dense", "dense result")]
    result = reciprocal_rank_fusion(
        lexical,
        dense,
        lexical_weight=lexical_weight,
        dense_weight=dense_weight,
        rank_constant=1,
    )
    assert [row["chunk_id"] for row in result] == [expected_id]
    assert result[0]["retrieval_sources"] == [expected_source]


def test_fusion_deduplicates_within_each_source_and_limits_results():
    lexical = [item("A", "first"), item("A", "duplicate"), item("B", "second")]
    result = reciprocal_rank_fusion(lexical, [], limit=1)
    assert len(result) == 1
    assert result[0]["chunk_id"] == "A"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"rank_constant": 0},
        {"limit": 0},
        {"lexical_weight": -1},
        {"lexical_weight": 0, "dense_weight": 0},
    ],
)
def test_fusion_rejects_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        reciprocal_rank_fusion([], [], **kwargs)
