# Offline retrieval evaluation

This folder provides a minimal reproducible metric harness. It does **not** contain a claimed benchmark or fabricated labels.

## Protocol

1. Build a query set with domain-qualified reviewers. Include English, Urdu-script, Roman Urdu/Hinglish, transliteration variants, ambiguous questions and questions that should abstain.
2. Annotate each query with exact source identifiers, not just topic names. Quran identifiers should include surah and ayah; Hadith identifiers must include the collection/edition and stable hadith number where available.
3. Keep a development split for threshold tuning and a held-out test split for final reporting. Freeze the test labels before evaluating.
4. Run the same fixed questions through each retrieval baseline and save retrieved source IDs in rank order.
5. Compute Recall@5, MRR, nDCG@5 and abstention accuracy using `python evaluation/metrics.py evaluation/results.jsonl`.
6. Report corpus version, query-set size, language distribution, reviewer process, code commit, thresholds and date alongside results.

## Result record format

Each JSONL row should contain:
- `id`: stable case ID
- `expected_source_ids`: list of reviewed relevant source IDs
- `retrieved_source_ids`: source IDs in rank order
- `should_abstain`: reviewer label
- `did_abstain`: system outcome

A small convenience sample is not a representative benchmark. Do not claim model accuracy from retrieval metrics; evaluate generated answer correctness, faithfulness and citation validity separately with a reviewed rubric.
