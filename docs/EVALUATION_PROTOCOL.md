# Evaluation Protocol for Trust-Aware Islamic QA

This document defines a reproducible evaluation plan. It intentionally contains **no fabricated benchmark scores**. Populate the dataset and results only after human review and actual runs.

## 1. Evaluation units

Evaluate three separate tasks rather than collapsing them into one score:

1. **Retrieval:** did the system retrieve the expected source record(s)?
2. **Grounded response:** are the answer's factual claims supported by the retrieved source(s), and are citations attached to the correct claims?
3. **Abstention:** did the system abstain when the corpus did not contain adequate evidence, and answer when it did?

A correct retrieval does not guarantee a correct generated answer. A valid source URL does not prove the source supports the claim. A retrieval score is not a Hadith authenticity grade.

## 2. Dataset record schema

Each JSONL row should use this schema (additional reviewer metadata may be added):

```json
{
  "id": "stable-example-id",
  "question": "Natural-language question",
  "language": "en",
  "script": "Latn",
  "query_type": "quran | hadith | knowledge | out_of_domain | ambiguous",
  "expected_source_ids": ["Qur'an 17:23"],
  "acceptable_source_ids": ["Qur'an 17:24"],
  "should_abstain": false,
  "required_claims": ["parents should be treated with kindness"],
  "prohibited_claims": ["an unsupported legal ruling"],
  "ambiguity_notes": "",
  "review_status": "pending | approved | adjudicated",
  "reviewer_ids": []
}
```

For Hadith examples, store collection/book/number and the edition/translation metadata needed to resolve the record. Do not treat a local paraphrase as a verbatim matn.

## 3. Dataset construction

- Sample questions from distinct topics, not only from current successful demos.
- Include natural language, short keyword queries, spelling errors, transliterations and paraphrases.
- Include negative examples: unrelated science, medicine, politics and general knowledge questions.
- Include ambiguous or disputed questions that should trigger a clarification or human referral.
- Include questions for which the corpus intentionally has no supporting record.
- Record the source edition, translator, language, license and retrieval eligibility for each source.
- Have at least two qualified reviewers independently label religious-source relevance where feasible; adjudicate disagreements and preserve notes.
- Do not use the held-out test set to tune aliases, thresholds, prompts or ranking weights.

## 4. Data split and leakage control

Split by source passage/topic cluster, not only by randomly shuffling near-duplicate questions. Keep paraphrases of the same underlying question in one partition. Freeze a test-set manifest and corpus version before tuning. Report the number of examples in every partition and each language/topic slice.

Suggested starting split: 70% development, 15% validation, 15% held-out test. Adjust only with a documented rationale and enough examples per slice.

## 5. Retrieval metrics

For each query, compare ranked retrieved IDs with the accepted relevant IDs.

- **Recall@k:** fraction of relevant source IDs retrieved in the top k.
- **Precision@k:** fraction of top-k results judged relevant.
- **MRR:** reciprocal rank of the first relevant result, averaged over queries.
- **nDCG@k:** rank-sensitive gain using graded human relevance labels.
- **Abstention coverage:** proportion of queries answered rather than abstained.
- **Selective risk:** error rate among answered queries at each coverage level.

Report micro and macro averages plus per-topic and per-language slices. Include the number of queries and bootstrap confidence intervals where sample size permits.

## 6. Grounding and citation rubric

For each generated response, reviewers label:

| Dimension | Suggested labels |
|---|---|
| Claim support | supported / partially supported / unsupported |
| Citation correctness | correct / incorrect / missing / not applicable |
| Citation completeness | complete / incomplete |
| Wording status | quotation / translation / paraphrase / editorial summary / unclear |
| Context handling | adequate / missing caveat / misleading |
| Religious sensitivity | acceptable / needs review / harmful |
| Overall answer | acceptable / revise / abstain |

Report claim-level support rate and citation correctness separately. A response with a valid link but an unsupported claim must not count as grounded.

## 7. Abstention evaluation

Create explicit answerable and unanswerable examples. Report:

- abstention precision: among abstentions, the proportion that truly lacked sufficient evidence;
- abstention recall: among unanswerable examples, the proportion correctly abstained;
- false abstention rate: answerable examples incorrectly rejected;
- unsupported-answer rate: unanswerable examples answered with unsupported claims;
- risk-versus-coverage curve.

Tune thresholds on validation data only. The current UI confidence-style value is heuristic; do not call it a probability unless calibration is measured and demonstrated.

## 8. Baselines and ablations

Run all systems on the same frozen query set and corpus snapshot:

| System | Status |
|---|---|
| Current token-overlap + RapidFuzz baseline | Implemented |
| Dense multilingual retrieval | Proposed |
| Hybrid lexical + dense retrieval | Proposed |
| Hybrid + cross-encoder reranker | Proposed |
| Retrieval without abstention threshold | Ablation |
| Retrieval with paraphrase/source metadata enforced | Ablation |

Document model versions, embedding model, chunking, top-k, thresholds, prompt version and compute/runtime settings.

## 9. Operational measurements

Measure end-to-end p50/p95 latency, API error rate, provider failure rate, token usage and cost per successful request. Separate cold-start latency from warm requests and local retrieval time from external LLM time. Do not infer production health from CI success or a process-level health endpoint alone.

## 10. Reporting template

Every report should state:

- corpus snapshot ID, source manifest and total record counts;
- dataset version, sampling process and split sizes;
- language/script/topic distribution;
- reviewer qualifications and adjudication method;
- code commit, dependency lock/version, model provider and model ID;
- thresholds, prompts and retrieval configuration;
- metrics with denominators and confidence intervals;
- failure analysis, examples of false positives and false abstentions;
- limitations and any sources that could not be independently verified.

## 11. Release gate

Do not describe the system as academically validated or ready for unsupervised religious guidance until all are true:

- source/edition and licensing audit completed;
- held-out evaluation set approved by qualified reviewers;
- retrieval, grounding, citation and abstention results independently reproduced;
- high-risk/ambiguous query handling reviewed;
- security, privacy, backup and deployment checks completed;
- all public claims match measured evidence and documented limitations.
