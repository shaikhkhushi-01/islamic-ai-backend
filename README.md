# Evidence-Grounded Islamic Question Answering Assistant

**A research-oriented prototype for provenance-aware retrieval, grounded generation, and uncertainty-aware abstention in Islamic question answering.**

[![Backend CI](https://github.com/shaikhkhushi-01/islamic-ai-backend/actions/workflows/backend-tests.yml/badge.svg)](https://github.com/shaikhkhushi-01/islamic-ai-backend/actions)

| Resource | Link |
|---|---|
| Live application | https://islamic-ai-frontend.vercel.app/ |
| Backend health endpoint | https://islamic-ai-backend-b4z6.onrender.com/health |
| API documentation | https://islamic-ai-backend-b4z6.onrender.com/docs |
| Research brief | [docs/MBZUAI_RESEARCH_BRIEF.md](docs/MBZUAI_RESEARCH_BRIEF.md) |
| Evaluation protocol | [docs/MBZUAI_EVALUATION_PROTOCOL.md](docs/MBZUAI_EVALUATION_PROTOCOL.md) |

> **Project status — working prototype, not a validated research system.** The application is deployed and has automated regression tests. Its current retrieval baseline is lexical/fuzzy rather than embedding-based. The scripture corpus is small and curated; answers and source matches have not undergone independent, systematic scholarly adjudication. No benchmark accuracy or state-of-the-art claim is made.

---

## 1. Project overview

Large language models can generate fluent answers while obscuring the evidence behind individual claims. In a sensitive domain such as Islamic knowledge, this creates specific risks: a paraphrase may be mistaken for a verbatim translation, a topical match may be presented as supporting evidence, or a confident response may be produced when the available sources are insufficient.

This project investigates a more cautious question-answering workflow:

1. retrieve candidate knowledge and scripture records;
2. preserve source identifiers and available provenance metadata;
3. distinguish paraphrase from direct source wording where metadata permits;
4. constrain generation using retrieved context; and
5. abstain when the available evidence is insufficient or cannot be responsibly verified.

The intended contribution is an **inspectable engineering prototype and a research framework** for studying evidence visibility, citation relevance, and abstention. It is an educational information tool—not a mufti, fatwa engine, or substitute for qualified scholarship.

## 2. Research direction

**Working research title:** *A Trust-Aware Islamic Question Answering Assistant: Provenance-Aware Retrieval, Grounded Generation, and Calibrated Abstention.*

### Research questions

- **Retrieval relevance:** How well does a lexical/fuzzy baseline retrieve relevant Quran and Hadith records from natural-language questions, including spelling and transliteration variation?
- **Evidence traceability:** Can source identifiers, links, and wording-status labels help users and reviewers inspect the basis of an answer?
- **Citation support:** Do displayed references actually support the claims they accompany, rather than merely sharing a topic?
- **Abstention:** Can explicit evidence thresholds reduce unsupported answers while maintaining useful coverage of answerable questions?
- **Comparative evaluation:** How does the current baseline compare with future multilingual dense, hybrid, and reranked retrieval systems on a human-reviewed test set?

These are research questions, not results already established by the application.

## 3. What is implemented

| Component | Current implementation |
|---|---|
| User interface | Static HTML, CSS, and vanilla JavaScript |
| API layer | Python and FastAPI |
| Authentication | Password hashing and JWT bearer-token authentication |
| Application structure | Modular monolith with route, service, and model layers |
| Persistence | SQLite-backed user, knowledge, history, and feedback data |
| Knowledge retrieval | Chunking, token overlap, and RapidFuzz-based lexical/fuzzy matching |
| Scripture lookup | Local JSON collections for Quran and Hadith records |
| Generation | Groq API integration with configurable model selection |
| Quality controls | Context sufficiency checks, abstention paths, source metadata, and regression tests |
| Deployment | Vercel frontend and Render backend |

### Corpus snapshot

The repository's documented local scripture data snapshot contains:

- **Quran:** 39 records across 18 topics.
- **Hadith:** 5 records across 5 topics.

These are record counts for the current project corpus—not complete coverage of either scripture. The records should not be treated as a comprehensive or independently authenticated religious knowledge base.

### Retrieval terminology

The current knowledge retrieval is a **lexical/fuzzy baseline** using token overlap and RapidFuzz similarity. It is not a vector database, embedding-based semantic search, or a learned reranking pipeline. The term “RAG” may describe the broad retrieve-then-generate workflow, but it must not be taken to imply that dense vector retrieval is implemented.

Any confidence-style value shown by the application is a heuristic retrieval signal, not a calibrated probability that an answer is correct.

## 4. System architecture

The deployed backend is a modular monolith.

```text
Browser application
  HTML / CSS / JavaScript
          |
          | HTTPS + bearer token
          v
FastAPI application
  |-- Authentication and user access
  |-- Chat and conversation history
  |-- Feedback and administrative routes
          |
          v
Chat / service orchestration
  |-- Query handling and context checks
  |-- Quran JSON lookup
  |-- Hadith JSON lookup
  |-- Knowledge-base retrieval
  |-- Prompt construction and response handling
          |
          +------ SQLite persistence
          +------ Local scripture JSON records
          +------ Groq API (when generation is invoked)
```

### Request lifecycle

1. An authenticated user submits a question through the browser.
2. The frontend sends the request to the FastAPI backend with a bearer token.
3. The API validates the request and the service layer coordinates retrieval.
4. Relevant knowledge and scripture candidates are selected using the implemented lexical/fuzzy lookup paths.
5. Context sufficiency and source-handling rules determine whether generation can proceed or the system should abstain.
6. When generation is used, the configured Groq model receives the question and selected context.
7. The backend returns the response and available reference metadata; conversation data is persisted.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for implementation details.

## 5. Research methodology and evaluation plan

A credible evaluation requires a versioned dataset, explicit annotation rules, held-out examples, and qualified human review. The proposed study separates retrieval quality from answer quality.

| Evaluation layer | Candidate measures |
|---|---|
| Retrieval | Recall@k, Precision@k, MRR, nDCG@k, human relevance |
| Claim grounding | Claim support rate, unsupported-claim rate, answer faithfulness |
| Citation quality | Reference validity, source-to-claim support, wording-status correctness |
| Abstention | Abstention precision/recall, false abstention, unsupported-answer rate |
| Robustness | Transliteration, spelling, paraphrase, ambiguity, language/script slices |
| Operations | p50/p95 latency, error rate, provider failure rate, cost per request |
| User experience | Task completion, source comprehension, calibrated trust (subject to ethics review) |

### Proposed comparison

The current baseline can be compared with the following future systems:

1. lexical token overlap + RapidFuzz (**implemented baseline**);
2. multilingual dense retrieval (**proposed**);
3. hybrid lexical + dense retrieval (**proposed**);
4. hybrid retrieval with a cross-encoder reranker (**proposed**.

The latter three are research extensions and must not be represented as current features until implemented and evaluated.

### Evaluation safeguards

- Maintain separate development and held-out test sets.
- Record expected source IDs and whether abstention is appropriate.
- Include spelling, transliteration, ambiguity, unsupported, and out-of-domain cases.
- Evaluate retrieval relevance separately from whether a generated claim is supported.
- Record source edition, translation, attribution, and wording status where available.
- Use qualified reviewers for religious-content adjudication; document reviewer disagreement.
- Publish sample size, annotation protocol, metric scripts, and failure cases alongside any reported result.

No accuracy, citation-precision, faithfulness, hallucination-rate, latency, or multilingual-quality result should be claimed until it has been measured under a documented protocol.

## 6. Observed functional checks

The repository's research brief documents selected user-observed smoke tests and their limitations. Examples include:

- selected Hadith prompts returning intended local references;
- an out-of-domain question receiving an abstention-style response rather than fabricated Islamic citations;
- an intentions-Hadith prompt abstaining when the reviewed local corpus could not verify the requested narration;
- a Quran-only citation-scope regression test added to prevent generic Hadith matches from being attached to explicitly Quran-scoped questions.

These are **functional examples, not a representative benchmark or proof of religious correctness**. Automated tests verify software behavior under test conditions; they do not establish that a retrieved source is authentic, correctly interpreted, or sufficient to support a religious claim.

The latest backend CI run associated with the Quran-only citation-scope fix completed successfully. The Render deployment for merge commit `ad4be9cd06b4ee50126411524fe88f1bbd4a4efb` was reported as **live**. Production behavior should still be rechecked through the deployed UI after material changes.

## 7. Local development

### Requirements

- Python 3.10+ (use the version supported by the repository and deployment configuration).
- A Groq API key for live language-model generation.
- Git.

### Setup

```bash
git clone https://github.com/shaikhkhushi-01/islamic-ai-backend.git
cd islamic-ai-backend

python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Create a local `.env` file. Do not commit it.

```env
SECRET_KEY=<long-random-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=<your-groq-api-key>
# Optional model override, if enabled for your Groq account:
GROQ_MODEL=openai/gpt-oss-120b
```

Start the API:

```bash
uvicorn main:app --reload
```

- Health endpoint: `http://127.0.0.1:8000/health`
- Interactive API docs: `http://127.0.0.1:8000/docs`

The frontend is a static HTML/CSS/JavaScript application. Serve its directory with a local static server and configure its API base URL to point to the local backend.

### Tests

Run the repository's automated test suite using the command configured in CI:

```bash
python -m pytest -q
```

For reproducible research, also record the Python version, dependency lock/snapshot, Git commit, corpus hashes, model identifier, and evaluation configuration.

## 8. Documentation map

- [Architecture](docs/ARCHITECTURE.md) — components and request lifecycle.
- [API reference](docs/API.md) — HTTP routes and request/response contracts.
- [Developer guide](docs/DEVELOPMENT.md) — local development and contribution workflow.
- [Quality and limitations](docs/QUALITY_AND_LIMITATIONS.md) — security, known constraints, and quality considerations.
- [MBZUAI research brief](docs/MBZUAI_RESEARCH_BRIEF.md) — research motivation, questions, method, and roadmap.
- [Evaluation protocol](docs/MBZUAI_EVALUATION_PROTOCOL.md) — proposed reproducible evaluation process.

## 9. Responsible use, provenance, and limitations

This project handles religious information, so source traceability and careful uncertainty communication are central design requirements.

- The assistant is for educational exploration; it does not issue fatwas or replace qualified scholars.
- A retrieval match is not proof of authenticity, authority, or interpretive correctness.
- Hadith authenticity must not be inferred from a fuzzy score or a record's presence in the local corpus.
- Editorial summaries must not be presented as verbatim source text.
- Unknown translator, edition, or provenance metadata must remain explicitly unknown.
- Disputed, ambiguous, jurisprudential, or personally consequential questions require qualified human guidance.
- The corpus is small and incomplete; a missing result does not imply that no relevant Islamic source exists.
- Lexical/fuzzy retrieval can miss paraphrases and can return imperfect matches.
- No embedding model, vector database, or learned reranker is currently implemented.
- Confidence-style UI values are heuristic, not calibrated correctness probabilities.
- No independent scholarly adjudication or representative benchmark has been completed.
- Production availability depends on hosting and the external model provider; automated CI does not guarantee either.

## 10. Roadmap

| Priority | Workstream | Research / engineering deliverable |
|---|---|---|
| P0 | Corpus governance | Source and edition manifest, provenance audit, licensing review, reviewer workflow |
| P0 | Evaluation dataset | Versioned human-reviewed queries, gold source IDs, abstention labels |
| P1 | Retrieval comparison | Multilingual dense retrieval, hybrid retrieval, reranker experiments |
| P1 | Claim-level grounding | Structured claim-to-source mapping and citation-support checks |
| P1 | Abstention calibration | Threshold selection on held-out data; clearer uncertainty labels |
| P1 | Reliability | Rate limits, backup/restore, migration plan, monitoring, deployment smoke tests |
| P2 | Multilingual evaluation | Arabic-script, English, and transliteration slices with qualified reviewers |
| P2 | Human-in-the-loop review | Review queue, adjudication notes, correction history, audit trail |

## 11. Reproducibility checklist

Before a formal academic demonstration, report, or paper, freeze and record:

- exact Git commit and release tag;
- Python and dependency versions;
- corpus file hashes, record counts, source/edition manifest, and licensing status;
- provider and exact model identifier;
- dataset version, split strategy, sample size, and query distribution;
- retrieval parameters, thresholds, and generation settings;
- reviewer qualifications, annotation rubric, and adjudication procedure;
- raw predictions, metric scripts, uncertainty intervals, and representative failures;
- deployment environment and timestamp of the production smoke test.

## 12. Academic positioning

The strongest defensible framing is an **early-stage research prototype plus a testable research agenda** for evidence-aware Islamic question answering. It provides a concrete system on which to investigate retrieval relevance, source-to-claim traceability, and abstention. It does not yet establish benchmark superiority, scholarly reliability, or production readiness for religious decision-making.

For an academic review, the central contribution to assess is the problem formulation and evaluation plan: how source provenance, citation support, and calibrated abstention can be measured and improved in a sensitive-domain question-answering system.

---

## License

No open-source license is currently specified. Unless a license is added, do not assume that the repository may be redistributed or reused under an open-source license. Check the rights and attribution requirements for every third-party dataset and source before redistribution.
