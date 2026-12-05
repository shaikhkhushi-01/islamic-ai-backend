# Security, limitations and evaluation

## Startup and admin-account safety

- The application must not overwrite an existing administrator's password on every startup.
- On a fresh database, an initial admin can be created by explicitly setting `ADMIN_EMAIL`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` in the deployment environment.
- If those optional variables are absent, startup seeds the starter knowledge base but does not create a default admin account.
- Existing admin records are left unchanged. Rotate an administrator password through a deliberate account-management procedure.
- Never commit real values for these variables.

## Security review notes

- Keep `.env`, API keys, JWT secrets, database files and deployment credentials out of Git.
- Production secrets belong in hosting-provider environment settings.
- Use a unique, high-entropy `SECRET_KEY`; rotate it through a planned deployment procedure.
- Verify token lifetime and secret configuration before production releases.
- Grant admin access intentionally; do not rely on obscurity of the admin page URL.
- Restrict CORS to known frontend origins. Avoid wildcard origins when credentials are enabled.
- Use parameterized SQL and validate user-controlled input.
- Add rate limiting, request-size limits and abuse monitoring before significant public traffic.
- Review dependency versions and update them deliberately with regression tests.
- Confirm that user-owned history and feedback endpoints always scope database queries to the authenticated user.

## Functional limitations to disclose

1. **Retrieval method:** the knowledge RAG implementation uses query-token overlap and RapidFuzz token-set similarity. It does not currently use embedding-based retrieval, a vector database, or a learned reranker.
2. **Chunking:** knowledge content is split into fixed 700-character slices. This is deterministic but may split a paragraph or source passage.
3. **Quran/Hadith lookup:** current modules use fuzzy matching against local JSON files. They do not independently authenticate the source, chain, edition, translation or legal interpretation.
4. **Confidence display:** the confidence-style score is heuristic. It is not calibrated against a labelled dataset and must not be presented as a probability of correctness.
5. **Safety validation:** current rule-based response checks are limited heuristics, not a comprehensive hallucination detector or religious ruling validator.
6. **Evaluation evidence:** no accuracy, faithfulness, citation precision, hallucination rate, multilingual-quality or latency claim should be made without a reproducible protocol and recorded results.
7. **Domain caution:** Islamic answers can differ by scholarly tradition and context. The assistant is an educational aid, not a replacement for qualified scholars.

## Automated regression tests

Run deterministic unit tests with:

```bash
python -m unittest discover -s tests -v
```

These tests do not replace API integration tests, live provider tests, scholarly citation review or production end-to-end testing. Record the exact Python version, dependency set, command and result for reproducibility.

## Evaluation dataset design

Create a versioned, human-reviewed evaluation set before publishing numerical performance claims. Each example should include:

| Field | Description |
|---|---|
| `id` | Stable example identifier |
| `question` | User question |
| `language` | Language and script |
| `expected_source_type` | Quran, Hadith, knowledge base or abstain |
| `expected_source_ids` | Exact expected verse/hadith/knowledge identifiers |
| `reference_answer` | Reviewed key points, not necessarily one exact wording |
| `required_citations` | Authoritative reference identifiers |
| `should_abstain` | Whether available evidence is insufficient |
| `reviewer_notes` | Ambiguity, madhhab/context caveats and reviewer rationale |

Keep train/dev/test partitions separate. Avoid tuning thresholds on the held-out test set. Have domain-qualified reviewers adjudicate religious content and record disagreements.

## Metrics to report

- **Retrieval:** Recall@k, MRR and nDCG, plus human relevance judgments.
- **Generation:** factual correctness, completeness and groundedness judged by reviewers.
- **Citations:** exact-reference validity and whether each cited source supports the associated claim.
- **Safety:** appropriate abstention on unsupported/ambiguous questions and rate of unsupported claims.
- **Operations:** p50/p95 latency, request error rate and external API failure rate.
- **Robustness:** performance by language/script, spelling variation, transliteration and paraphrase.

Report dataset size, sampling method, language coverage, reviewer qualifications, model/version, date and scoring rubric alongside every result. Include confidence intervals where appropriate; do not present a small convenience sample as a general accuracy benchmark.

## Proposed research comparisons

A defensible academic study can compare the existing lexical/fuzzy baseline against BM25 and an embedding-based retriever on the same fixed dataset. Keep the generation model and prompt constant when measuring retrieval differences. Then evaluate citation grounding and answer quality separately. These are proposed experiments, not currently implemented results.


## Scripture citation provenance

- Local Quran and Hadith records carry a canonical reference label and a source URL for user inspection.
- Quran English wording is marked as a legacy excerpt/paraphrase where translator attribution is not recorded; it must not be presented as a verified named translation.
- Hadith text is explicitly marked as a paraphrase/summary, not a direct quotation. The linked collection reference is for source inspection; it is not an independent grading of the chain or edition.
- Search scores indicate lexical retrieval relevance only. They do not establish that a religious claim is authentic, complete or applicable.
- The local corpus is deliberately small and incomplete. If no sufficiently relevant record is found, the lookup returns no result rather than claiming comprehensive coverage.
- Before public scholarly use, have qualified reviewers verify every Arabic source, translation, hadith numbering/edition, grading and claim-to-citation relationship.
