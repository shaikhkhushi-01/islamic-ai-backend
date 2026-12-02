# Limitations and Responsible Use

## Retrieval
The knowledge-base retriever uses token overlap and RapidFuzz similarity. It can miss paraphrases, rank superficially similar passages, and perform poorly on languages/scripts not represented in tokenization and source data. Character-based chunks may split passages at unsuitable boundaries.

## Religious source coverage
Quran and Hadith answers depend on bundled records and search logic. Dataset provenance, translation edition, hadith grading, and completeness must be documented before coverage claims are made. A citation string alone does not prove a generated claim is supported by that source.

## Generation and validation
The Groq model can produce incorrect, incomplete, or unsupported statements. Response validation and confidence services are heuristic checks, not formal proof or calibrated probabilities.

## Evaluation gap
No verified end-to-end benchmark dataset or quality result is currently included. Claims about accuracy, hallucination reduction, citation reliability, multilingual performance, or latency require measured, reproducible evidence.

## High-stakes topics
The assistant is not a mufti and does not issue authoritative fatwas. It must not replace qualified scholars. Sensitive personal, medical, legal, financial, or emergency matters require appropriate human expertise and support.

## Roadmap
1. Establish source provenance and a reviewed question-answer evaluation set.
2. Measure retrieval Recall@k and MRR.
3. Measure answer faithfulness and citation correctness with qualified reviewers.
4. Add tests for authentication, authorization, error handling, and API contracts.
5. Evaluate multilingual and adversarial queries before claiming support.
6. Consider dense retrieval only after a baseline and resource budget are established.
