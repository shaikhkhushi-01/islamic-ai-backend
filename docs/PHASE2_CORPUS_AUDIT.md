# Phase 2 — Corpus Audit (Milestone 2.1)

**Audit type:** Read-only repository corpus audit  
**Audited ref:** `main` at the time of inspection  
**Scope:** `data/quran.json`, `data/hadith.json`, database schema and corpus documentation  
**Data changes:** None. No production records were modified.

## Executive summary

The repository contains a small starter corpus, not yet a reliable or comprehensive Islamic source corpus.

| Dataset | Records | Duplicate stable IDs | Missing required metadata fields | Wording classification |
|---|---:|---:|---:|---|
| Qur'an | 39 | 0 | 0 | 32 paraphrases; 7 legacy excerpt/paraphrase records |
| Hadith | 5 | 0 | 0 | 5 paraphrase/summary records |

The current files have source links and stable reference labels, but they are not yet sufficient for scholarly-grade attribution or comprehensive coverage.

## Findings

### 1. Qur'an dataset

- 39 records were parsed successfully as JSON.
- Stable reference keys `surah_number:ayah` are unique in this snapshot.
- Required structural fields are populated: surah, surah number, ayah, topic, text, reference, source URL, translation attribution and wording type.
- All 39 source URLs use the expected HTTPS Quran.com domain.
- 32 records explicitly identify their text as an editorial paraphrase/summary and state that they are not verbatim translations.
- 7 older records are labelled `excerpt_or_paraphrase`; their translation attribution says the translator is not recorded. These are provenance gaps and must not be displayed as verified verbatim translations.
- No Arabic source text, named translator/edition, publication metadata, or corpus version is stored in these records.
- Coverage is highly selective: 39 ayat across 18 topics is not a complete Qur'an corpus.

### 2. Hadith dataset

- 5 records were parsed successfully as JSON.
- Stable keys `collection:number` are unique in this snapshot.
- Required structural fields are populated: topic, collection/book, hadith number, text, reference, source URL, wording type and wording status.
- All 5 source URLs use the expected HTTPS Sunnah.com domain.
- All 5 records are summaries/paraphrases, not direct quotations.
- No Arabic matn, named translation/edition, narrator/isnad fields, explicit hadith grading, grading authority, or grading source is stored.
- The five records cover only prayer, parents, patience, kindness and honesty. This is not broad Hadith coverage.
- A source link and collection label alone do not establish authenticity or a particular grading.

### 3. Database and deployment boundary

The application schema currently defines a general `knowledge` table with `topic`, `content`, `type`, `detailed_content` and free-text `reference` fields. Qur'an and Hadith records are loaded from repository JSON files by their lookup modules; they are not represented by dedicated normalized scripture tables in the current schema.

The repository documents PostgreSQL through `DATABASE_URL`, while local development uses SQLite. A connection string being configured does not establish that the production database contains the expected records or that historical SQLite data was migrated.

**Production database row counts and data quality were not inspected in this read-only repository audit.** No production SQL connection or safe read-only database query result was available during this audit. Do not infer production counts from these JSON files.

## Risk register

| Risk | Severity | Evidence | Required action |
|---|---|---|---|
| Very small corpus | High | 39 Qur'an + 5 Hadith records | Plan source-by-source expansion and publish coverage boundaries |
| Translator/edition missing | High | 7 legacy Qur'an records have unknown translator; all lack edition metadata | Identify and record an approved translation/edition or retain as clearly labelled paraphrase |
| No Arabic text | High | No Arabic field in either dataset | Add source-language text from a permitted, verified edition with integrity checks |
| Hadith grading absent | High | No grading fields or authority recorded | Verify each hadith against a named edition and record grading only when explicitly sourced |
| Paraphrase could be mistaken for quotation | High | Records include short English renderings and summaries | Enforce explicit wording type and attribution in API/UI |
| Limited topic coverage | High | Current topics are selective | Define topic taxonomy and coverage matrix before expansion |
| Production DB state unknown | High | No production read-only DB inspection | Obtain a verified backup and run a read-only schema/count/data-quality audit before migration |
| Licensing/provenance incomplete | Medium/High | No per-record license/edition metadata | Record source, edition, rights/license and retrieval/version details |

## Phase 2 data contract (proposed)

Every source record should carry, where applicable:

- `record_id`: stable, deterministic identifier
- `source_type`: quran, hadith, tafsir, fiqh, seerah or topic
- `topic_id`: controlled topic taxonomy identifier
- `language` and `text_ar`: original-language text where available and verified
- `text`: display text
- `text_type`: verbatim_translation, paraphrase, editorial_summary or commentary
- `translator` / `editor` and `edition`
- `source_name`, `book_or_surah`, `chapter`, `verse_or_hadith_number`
- `hadith_grade`, `grading_authority` and `grading_reference` only when applicable and verifiably sourced
- `source_url`, `license` / rights note, `retrieved_at`, `corpus_version`
- `verification_status`, `verified_by`, `verified_at`, and review notes

Do not fabricate missing fields. Unknown values must remain explicitly unknown/pending verification.

## Audit validation performed

- JSON parsing for both source files.
- Required-field presence checks.
- Duplicate stable-ID checks.
- Expected source-domain checks.
- Wording-classification counts.
- Topic coverage extraction.
- Read-only inspection of the current database schema and source-corpus documentation.

These checks validate file structure and metadata presence only. They do **not** prove verse wording, verse-reference correctness, hadith authenticity, translation accuracy, scholarly agreement, or live production database integrity.

## Next actions to complete Phase 2

1. Approve a source/edition policy and licensing constraints.
2. Resolve the 7 legacy Qur'an attribution gaps; keep all paraphrases visibly labelled.
3. Select a verifiable Hadith edition and record grades only with their grading authority and evidence.
4. Define the topic taxonomy and coverage targets (Tawheed, Salah, Sawm, Zakat, Hajj, Qur'an, Hadith, Akhlaq, Seerah, etc.).
5. Add a reproducible validator that checks reference syntax, stable IDs, metadata, wording labels, URLs, and topic coverage in CI.
6. Obtain/verify a production database backup, then run a read-only database inventory and compare it with repository seed data before any migration or destructive change.

## Completion status

**Milestone 2.1 — repository audit: completed.**  
**Phase 2 — reliable corpus: not complete.** The current corpus is structurally parseable but too small and has important source-attribution, Arabic-text, Hadith-grading, coverage, licensing and production-database verification gaps.
