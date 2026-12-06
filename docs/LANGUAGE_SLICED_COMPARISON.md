# Language-sliced retrieval comparison

Use `evaluation/compare_runs.py` to compare lexical, dense and hybrid result files against the same frozen, reviewed benchmark:

```bash
python -m evaluation.compare_runs --benchmark evaluation/multilingual_seed.jsonl --k 5 results/lexical.jsonl results/dense.jsonl results/hybrid.jsonl
```

Each result file must contain one row per approved benchmark ID, with `id`, `language`, `expected_source_ids`, `retrieved_source_ids`, `should_abstain`, and `did_abstain`.

The runner:
- refuses to score when there are no approved/adjudicated labels;
- requires identical IDs across every system, preventing cherry-picked subsets;
- checks language and abstention-label consistency;
- reports overall and per-language retrieval/abstention metrics.

Do not use the current 15-row seed as a gold benchmark: all its records are pending and have no expected source IDs. The comparison runner is infrastructure only; no model scores or claims are included.
