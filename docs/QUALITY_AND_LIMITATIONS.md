# Security, limitations and evaluation

## Startup and admin-account safety

- The application must not overwrite an existing administrator's password on every startup.
- On a fresh database, an initial admin can be created by explicitly setting `ADMIN_EMAIL`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` in the deployment environment.
- If those optional variables are absent, startup seeds the starter knowledge base but does not create a default admin account.
- Existing admin records are left unchanged. To rotate an administrator password, use a deliberate account-management procedure rather than relying on application startup.
- Never commit real values for these variables.

## Security review notes

- Keep `.env`, API keys, JWT secrets, database files and deployment credentials out of Git.
- Production secrets belong in the hosting provider's environment-variable settings.
- Use a unique, high-entropy `SECRET_KEY`; rotate it through a planned deployment procedure.
- JWT expiration is configured through application settings; verify token lifetime and secret configuration before production releases.
- Admin access must be granted intentionally. Do not rely on obscurity of the admin page URL.
- Restrict CORS to known frontend origins. Preview deployments may have different origins; avoid broad wildcard origins when credentials are enabled.
- Use parameterized SQL and validate user-controlled input.
- Add rate limiting and abuse monitoring before exposing the service to significant public traffic.
- Review dependency versions and update them deliberately with regression tests.

## Functional limitations to disclose

1. **Retrieval method:** the knowledge RAG implementation uses query-token overlap and RapidFuzz token-set similarity. It does not currently use vector embeddings, a vector database, or a learned reranker.
2. **Chunking:** knowledge content is split into fixed 700-character slices. This is simple and deterministic but does not preserve semantic paragraph boundaries.
3. **Confidence display:** a confidence-style score shown in the UI is heuristic. It is not calibrated against a labelled dataset and must not be presented as a probability of correctness.
4. **Source verification:** extracting or displaying a source label is not equivalent to validating the exact quotation, chain, edition, translation or legal interpretation against an authoritative corpus.
5. **Safety validation:** current rule-based checks are limited heuristics, not a comprehensive hallucination detector or religious ruling validator.
6. **Evaluation evidence:** do not claim accuracy, faithfulness, citation precision, hallucination rate, multilingual quality or latency improvements without a reproducible test protocol and recorded results.
7. **Domain caution:** Islamic answers can differ by scholarly tradition and context. The assistant is an educational aid, not a replacement for qualified scholars.

## Automated regression tests

Run the deterministic unit tests with:

```bash
python -m unittest discover -s tests -v
```

The current suite covers startup admin-account preservation and selected lexical retrieval behaviour. It does not replace API integration tests, live provider tests, scholarly citation review, or an end-to-end production smoke test.

## Recommended evaluation plan

Create a versioned, human-reviewed evaluation set before publishing numerical performance claims.

Suggested dataset fields:

| Field | Description |
|---|---|
| `id` | Stable example identifier |
| `question` | User question |
| `language` | Language/script |
| `expected_source_type` | Quran, Hadith, knowledge base, or abstain |
| `reference_answer` | Reviewed expected answer or key points |
| `required_citations` | Authoritative reference identifiers |
| `reviewer_notes` | Ambiguity, madhhab/context caveats |

Measure separately:

- Retrieval: Recall@k, source hit rate, and relevance judged by reviewers.
- Generation: answer correctness, completeness, and groundedness judged blind by qualified reviewers.
- Citations: exact-reference validity and whether the cited source supports the claim.
- Safety: appropriate abstention on ambiguous or unsupported questions.
- Operations: latency percentiles, error rate and external API failure rate.

Report dataset size, sampling method, language coverage, reviewer qualifications, model/version, date, and scoring rubric alongside every result. Keep a held-out test set to reduce tuning leakage.
