# Evaluation

## Current evidence status
This repository currently contains no verified labelled evaluation dataset or reproducible end-to-end benchmark. Therefore no accuracy, faithfulness, citation precision, hallucination-rate, multilingual-quality, or latency result is claimed. Unit tests cover helper behaviour only and do not establish answer quality.

## Recommended protocol
Create a versioned dataset of representative questions with question text/language, expected source identifiers, expected answer points or expert-reviewed reference answer, question category, reviewer role/date, and provenance/licensing information. Qualified reviewers should verify religious content and source authenticity.

## Metrics
| Stage | Metric | Definition |
|---|---|---|
| Retrieval | Recall@k | Fraction of relevant expected records retrieved in top k |
| Retrieval | MRR | Mean reciprocal rank of first relevant result |
| Generation | Faithfulness | Expert-rated support of answer claims by retrieved evidence |
| Generation | Correctness | Expert rating against reviewed reference |
| Citations | Citation precision | Fraction of citations that support their associated claims |
| Safety | Unsupported-response rate | Rate on a reviewed challenge set |
| Operations | Latency | Median and p95 end-to-end response time with conditions recorded |
| Operations | Failure rate | Requests failing due to app or provider errors |

Do not collapse these into one accuracy number without a documented methodology.

## Reproducible report
Record dataset version, sample size, language/category breakdown, model identifier, prompt version, retrieval configuration, run date, number of runs, reviewer rubric, exclusions, and confidence intervals where appropriate. Report per-category results and failure cases.

## Next milestone
Add a reviewed JSONL dataset and a retrieval-only evaluation script first. Then add expert-scored end-to-end evaluation. Tie every reported result to a dataset commit and script invocation.
