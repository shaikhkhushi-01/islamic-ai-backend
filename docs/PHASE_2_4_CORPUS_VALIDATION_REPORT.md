# Phase 2.4 — Starter Corpus Validation Report

**Scope:** Repository JSON files only: `data/quran.json` and `data/hadith.json`.  
**Method:** Read-only execution of the same structural rules implemented in `scripts/validate_corpus.py` against the current repository file contents. No source data was changed.  
**Important:** This is not a production Neon database audit, a live URL crawl, or expert religious/source verification.

## Summary

| Measure | Result |
|---|---:|
| Quran records | 39 |
| Hadith records | 5 |
| Total records | 44 |
| Unique Quran locators | 39 |
| Unique Hadith collection/number locators | 5 |
| Structural errors detected | 0 |
| Metadata/content warnings | 61 |

## Structural checks

No errors were detected for:
- Required fields covered by the validator.
- Surah number range and ayah bounds.
- Quran reference format and consistency with numeric locator.
- Duplicate Quran locators.
- Duplicate Hadith collection/number locators.
- Hadith reference consistency with collection and number.
- Allowed text-type labels.
- Absolute HTTPS URL syntax.

**Interpretation:** zero structural errors means the current records pass these limited machine checks. It does not establish that the quoted meaning, paraphrase, hadith attribution, grading, or linked page content is correct.

## Warning breakdown

| Warning | Count | Notes |
|---|---:|---|
| Quran Arabic text absent | 39 | All Quran entries currently contain English text only. |
| Quran translator/author attribution unresolved | 7 | Legacy entries explicitly say translator is not recorded. The remaining 32 are labelled editorial summaries/paraphrases. |
| Hadith Arabic matn absent | 5 | All Hadith entries are English summaries/paraphrases. |
| Hadith grading and named authority absent | 5 | No grade is inferred from collection name. |
| Hadith translation attribution absent | 5 | Translator/edition attribution is not currently recorded. |
| **Total warnings** | **61** | |

All five Hadith records already carry wording-status labels indicating they are summaries rather than direct quotations; no warning was raised for that field.

## Topic coverage snapshot

Topics represented in the 44 records:
- Patience (7)
- Charity (6)
- Parents (4)
- Hardship (3), justice (3), prayer (3)
- Gratitude, forgiveness, knowledge, character, honesty (2 each)
- Guidance, blessings, tawheed, fasting, faith, trust, righteousness, kindness (1 each)

This is a small starter dataset, not broad or balanced Quran/Hadith coverage. Topic counts are record tags, not a measure of coverage quality.

## Remediation queue

### Priority 1 — provenance and rights
1. Resolve translator/publisher/edition for the 7 legacy Quran renderings or keep them explicitly quarantined as unattributed legacy text.
2. Register source edition and rights/permission status for every translation and Hadith edition before further ingestion.
3. Do not mark a source approved solely because its URL is accessible.

### Priority 2 — primary text and edition metadata
4. Select a licensed Quran Arabic text edition; preserve exact Arabic and required license attribution.
5. For each Hadith record, identify the exact collection edition and numbering system, then obtain/verify Arabic matn and translation provenance from that edition.
6. Record grading assertions only with the named scholar/authority and cited work/locator. If not verified, retain unknown.

### Priority 3 — review and expansion
7. Source-check every record against the identified edition.
8. Keep paraphrases and summaries labelled as such; never convert them into direct quotations.
9. Expand coverage by topic only after the source registry and review workflow are operational.

## Validation limitations

- HTTPS validation checks URL syntax only; it does not request the URL or confirm page availability/content.
- The validator does not prove a Quran passage's meaning or Hadith text/numbering.
- The validator currently uses the repository JSON schema; it does not inspect Neon/Postgres production rows.
- It does not establish license compatibility, expert review, or authenticity grades.
- No records were edited, deleted, or imported during this audit.

## Phase 2.4 exit status

**Starter corpus structurally passes the implemented checks, but is not yet a verified corpus.** The 61 warnings are open provenance/content tasks. Phase 2 must not be marked complete until those are resolved or explicitly quarantined, and source-level/expert review and production data audit are complete.
