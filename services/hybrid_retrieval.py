"""Dependency-free rank fusion for lexical and optional dense retrieval.

This module combines ranked candidate lists; it does not create embeddings.
Dense results must come from an independently configured and evaluated encoder.
"""
from collections import defaultdict


def reciprocal_rank_fusion(
    lexical_results,
    dense_results,
    *,
    lexical_weight=1.0,
    dense_weight=1.0,
    rank_constant=60,
    limit=5,
):
    if rank_constant <= 0:
        raise ValueError("rank_constant must be positive")
    if limit <= 0:
        raise ValueError("limit must be positive")
    if lexical_weight < 0 or dense_weight < 0:
        raise ValueError("source weights must be non-negative")
    if lexical_weight == 0 and dense_weight == 0:
        raise ValueError("at least one source weight must be positive")

    scores = defaultdict(float)
    payloads = {}

    for source_name, results, weight in (
        ("lexical", lexical_results or [], lexical_weight),
        ("dense", dense_results or [], dense_weight),
    ):
        # A zero-weight source is disabled for this ablation and must not
        # contribute candidates to the fused result set.
        if weight == 0:
            continue
        seen = set()
        for rank, item in enumerate(results, start=1):
            source_id = item.get("chunk_id") or item.get("reference")
            if not source_id or source_id in seen:
                continue
            seen.add(source_id)
            scores[source_id] += weight / (rank_constant + rank)
            if source_id not in payloads:
                payloads[source_id] = dict(item)
            payloads[source_id].setdefault("retrieval_sources", []).append(source_name)

    ranked = []
    for source_id, score in scores.items():
        item = payloads[source_id]
        item["fusion_score"] = score
        ranked.append(item)
    ranked.sort(key=lambda item: (-item["fusion_score"], item.get("chunk_id") or item.get("reference") or ""))
    return ranked[:limit]
