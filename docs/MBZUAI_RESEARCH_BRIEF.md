# MBZUAI Research Brief: Evidence-Grounded Islamic Question Answering

## Project title

**A Trust-Aware Islamic Question Answering Assistant: Provenance-Aware Retrieval, Grounded Generation, and Calibrated Abstention**

## Executive summary

This project is a working prototype of an Islamic educational question-answering assistant. It combines a browser-based interface, a FastAPI application, authenticated user sessions, SQLite persistence, local Quran and Hadith excerpt collections, a lexical/fuzzy retrieval baseline, and optional Groq-hosted language-model generation.

The research direction is not to claim that a language model can issue religious rulings. It is to investigate how an AI assistant can make evidence visible, distinguish source text from editorial paraphrase, avoid unsupported answers, and communicate uncertainty in a sensitive knowledge domain.

**Current implementation must be described accurately:** the knowledge-base retriever is lexical/fuzzy (token overlap and RapidFuzz), not embedding-based RAG. The scripture modules are fuzzy lookups over small local JSON collections. The current snapshot contains 39 Quran records across 18 topics and 5 Hadith records across 5 topics. These counts describe the repository snapshot, not complete scripture coverage.

## Research problem

General-purpose language models can produce fluent answers while obscuring where a claim came from, blending sources, or responding confidently when evidence is weak. In a religious domain, this creates additional risks: paraphrases may be mistaken for quotations, a retrieval match may be mistaken for source authentication, and a model answer may be interpreted as a religious ruling.

The project explores a constrained alternative: retrieve a traceable source record, preserve its provenance and wording status, use generation only when appropriate, and abstain when the available evidence is insufficient.

## Research questions

1. **Retrieval:** How reliably can a lightweight lexical/fuzzy baseline retrieve relevant Quran and Hadith records from natural-language questions, including spelling and transliteration variation?
2. **Grounding:** Does showing source identifiers, links, and paraphrase/quotation labels help reviewers detect unsupported or misattributed claims?
3. **Abstention:** Can explicit relevance thresholds reduce unsupported answers without causing excessive abstention on answerable questions?
4. **Evaluation:** How do lexical/fuzzy retrieval and a future multilingual embedding + reranking pipeline compare on a human-reviewed, held-out dataset?
5. **Responsible use:** What review, provenance, and interface safeguards are needed before such a system can be used in a religious education context?

## System architecture (implemented)

The deployed codebase is a **modular monolith**, not a microservice or multi-agent system.

```text
Browser UI (HTML / CSS / JavaScript)
       |
       | HTTPS + bearer token
       v
FastAPI application
  |-- authentication / JWT
  |-- chat and history routes
  |-- feedback and admin routes
       |
       v
Service layer / chat orchestration
  |-- Quran local JSON lookup
  |-- Hadith local JSON lookup
  |-- SQLite knowledge retrieval
  |-- prompt construction / Groq completion
       |
       +--> SQLite user, history, knowledge, feedback data
       +--> Local Quran and Hadith JSON records
       +--> Groq API (when generation is used)
```

### Implemented components

- **Frontend:** static HTML, CSS and vanilla JavaScript.
- **API:** Python and FastAPI.
- **Authentication:** password hashing and JWT bearer-token protection.
- **Persistence:** SQLite for user, knowledge, history and feedback data.
- **Knowledge retrieval:** paragraph-aware chunking, token overlap, RapidFuzz similarity, explicit relevance thresholds and an abstention path.
- **Scripture lookup:** local JSON records with reference IDs, source URLs and wording/provenance metadata.
- **Generation:** Groq API integration with configurable model selection.
- **Quality checks:** unit, API integration, frontend/backend contract, retrieval, scripture lookup, Hadith lookup, mocked-provider and security regression tests.

## Research method and proposed study

### Phase 1 — Freeze and document a baseline

- Pin the exact code commit, dependency versions, model identifier and corpus snapshot.
- Build a versioned evaluation set with human-reviewed expected source IDs and abstention labels.
- Keep development data separate from a held-out test set.
- Record all query languages, scripts, transliterations, spelling variants and ambiguity notes.

### Phase 2 — Compare retrieval methods

Evaluate the current lexical/fuzzy baseline against proposed alternatives:

1. lexical token overlap + RapidFuzz (current baseline);
2. multilingual dense retrieval (proposed);
3. hybrid lexical + dense retrieval (proposed);
4. hybrid retrieval with a cross-encoder reranker (proposed).

Do not describe methods 2–4 as implemented until they exist and are tested.

### Phase 3 — Evaluate answer grounding and abstention

- Review whether each returned source actually supports the answer.
- Check that paraphrases are not rendered as direct quotations.
- Test unsupported, ambiguous, out-of-domain and adversarially phrased questions.
- Measure answer quality separately from retrieval quality.
- Have qualified domain reviewers adjudicate religious content and disagreements.

### Phase 4 — Human review and iteration

Use a documented rubric, reviewer notes, disagreement tracking and versioned corrections. A retrieval score is not a religious authenticity score. Source links are traceability aids, not proof that a chain, edition, translation or interpretation has been independently authenticated.

## Evaluation framework

| Layer | Metrics / checks |
|---|---|
| Retrieval | Recall@k, MRR, nDCG@k, precision@k, human relevance |
| Answer grounding | claim support rate, faithfulness, completeness, unsupported-claim rate |
| Citation quality | reference validity, source-to-claim support, wording-status accuracy |
| Abstention | abstention precision/recall, false abstention, unsupported-answer rate |
| Robustness | language/script, transliteration, spelling, paraphrase and ambiguity slices |
| Operations | p50/p95 latency, error rate, provider failure rate and cost per request |
| User experience | task completion, source comprehension and calibrated trust (with ethics review) |

No accuracy, faithfulness, citation precision, hallucination-rate, latency or multilingual-quality result should be reported until the protocol, sample size, reviewer process and measured outputs are available.

## Current evidence snapshot (not a benchmark)

- Repository corpus snapshot: **39 Quran records / 18 topics; 5 Hadith records / 5 topics**.
- The latest user-observed live smoke tests retrieved the intended references for two Hadith prompts: Sahih al-Bukhari 5970 (parents) and Sahih Muslim 2593 (gentleness).
- The user also observed a Quran response to the one-word query "kindness" returning Qur'an 17:23–24.
- An unrelated quantum-physics question produced an abstention-style response rather than fabricated Islamic citations.
- Prior selected Quran smoke tests covered patience, parents, gratitude, forgiveness, charity and justice.

These are selected functional demonstrations, not a random sample, independent scholarly review, or a general accuracy estimate. Production deployment health and live model-provider availability must be verified separately.


### Post-release live smoke test — 2026-12-11

The user manually exercised the deployed frontend after release commit `4703f52f44ea77f88ec6923c52857f89dbd64af8`. These are observed outputs from three prompts, not an independent accuracy evaluation:

| Prompt | Observed behavior | Assessment |
|---|---|---|
| “What does the Quran say about Salah?” | Returned paraphrases for Qur'an 4:103, 20:14, 29:45 and 2:45. It no longer claimed that Qur'an 4:103 itself enumerates five daily prayers. However, the footer still appended Sahih al-Bukhari 349 and Sahih Muslim 162a without explaining their relevance to the Quran-only answer. | **Partial pass:** answer-level overclaim corrected; citation-footer/source relevance remains a defect. |
| “Why is fasting prescribed in Islam?” | Explained fasting with Qur'an 2:183 and included Qur'an 2:184–185 and Sahih al-Bukhari 38 in the footer. | **Functional pass with review caveat:** the user-observed answer is broadly on-topic, but source-to-claim support and exact Hadith relevance have not been independently adjudicated. |
| “Explain the Hadith about intentions.” | Abstained, stating that the reviewed project sources could not verify the Hadith; footer showed “Insufficient reviewed evidence” and “No matching reviewed Hadith record,” with no unrelated citations. | **Pass for this negative test:** the system abstained rather than guessing wording, collection number or attribution. |

**Release verification:** Render reported deployment `dep-dcdspgd6e07s73a8r930` for commit `4703f52f44ea77f88ec6923c52857f89dbd64af8` as `live`. The user-observed frontend smoke tests above were performed against the deployed release; this is not a complete end-to-end test suite.

**Remaining issue:** Quran-only Salah answers should not carry unexplained Hadith references. Citation footers need to be scoped to the actual answer claims and source types, not merely to records retrieved during the request. The “Retrieval present — source accuracy not independently verified” label is appropriately cautious and must not be presented as a correctness score.

## Responsible-use and scholarly boundaries

- Present the assistant as an **educational information tool**, not a mufti, scholar or fatwa system.
- Keep Quran/Hadith source identifiers and links visible.
- Label editorial summaries as paraphrases and never imply they are verbatim translations.
- Record translation/edition and translator attribution where applicable; mark unknown attribution as unknown.
- Do not infer Hadith authenticity from retrieval score or inclusion in the local dataset.
- Escalate ambiguous, disputed or jurisprudential questions to qualified human review.
- Avoid presenting a single school-specific interpretation as universal.
- Protect account data, chat history and deployment secrets; test user isolation and access control.

## Known limitations

1. Small curated scripture corpus; not comprehensive Quran or Hadith coverage.
2. Fuzzy lexical lookup is not semantic understanding and may miss paraphrases or return imperfect matches.
3. No embedding model, vector database or learned reranker is currently implemented.
4. Hadith records are paraphrased summaries; this project has not independently authenticated chains or editions.
5. Some legacy Quran records have unknown translator attribution.
6. Confidence-style UI values are heuristic retrieval signals, not calibrated correctness probabilities.
7. Automated tests do not replace live provider checks, production end-to-end testing or scholarly review.
8. The current architecture is a single FastAPI application backed by SQLite; scale, backup, migration and availability characteristics need further engineering.

## Roadmap

| Priority | Workstream | Deliverable |
|---|---|---|
| P0 | Corpus governance | source/edition manifest, licensing review, provenance audit and reviewer workflow |
| P0 | Evaluation dataset | versioned human-reviewed queries, gold source IDs and abstention labels |
| P1 | Retrieval research | multilingual embeddings, hybrid retrieval and reranker comparison |
| P1 | Grounded generation | structured claims-to-citations, citation support checks and safer fallback |
| P1 | Calibration | calibrate abstention thresholds on held-out examples; rename heuristic UI labels |
| P1 | Security/operations | rate limits, backups, migrations, monitoring and deployment smoke tests |
| P2 | Multilingual evaluation | English, Arabic-script and transliteration test slices with reviewers |
| P2 | Human-in-the-loop | scholarly review queue, corrections and audit trail |

## What an academic review should assess

The strongest contribution is a **research plan and an inspectable prototype** for provenance-aware, uncertainty-conscious Islamic QA—not a claim of a completed state-of-the-art model. The key questions for review are the corpus governance strategy, evaluation design, retrieval comparison, citation-grounding protocol and qualified human-review process.

## Reproducibility checklist

Before a formal presentation or paper, record:

- Git commit SHA and release tag;
- Python and dependency versions;
- corpus file hashes, record counts and source/edition manifest;
- model provider, exact model ID and evaluation date;
- dataset version, train/dev/test split and query-language distribution;
- thresholds and all retrieval/generation settings;
- reviewer qualifications, rubric and adjudication procedure;
- raw predictions, metric scripts, confidence intervals and failure examples;
- deployment target and the exact production smoke-test timestamp.

