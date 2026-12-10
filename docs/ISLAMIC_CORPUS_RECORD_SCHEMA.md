# Corpus Record Schema — Logical Contract

Status: Proposed contract for Phase 2. This document does not migrate or modify the production database.

## Common fields

| Field | Type | Required | Meaning |
|---|---|---:|---|
| record_id | string | yes | Immutable internal identifier |
| record_type | enum | yes | quran_ayah, quran_translation, hadith, hadith_translation, tafsir, fiqh, seerah, topic_summary |
| source_id | string | yes | Foreign key to registered source/edition |
| source_locator | object | yes | Edition-specific stable location |
| text | string | yes | Exact stored text for this record |
| text_kind | enum | yes | verbatim_arabic, translation, paraphrase, summary, commentary |
| language | string | yes | Language tag such as ar, en, ur |
| attribution | object | yes | Translator/author/editor/publisher as applicable |
| rights_status | enum | yes | approved, restricted, permission_required, unknown, rejected |
| verification_status | enum | yes | unreviewed, machine_checked, source_checked, expert_reviewed, rejected |
| verified_by | string/null | conditional | Reviewer identity/role for human-reviewed states |
| verified_at | ISO-8601/null | conditional | Review timestamp |
| source_url | URI/null | recommended | Direct source/edition URL |
| source_version | string/null | recommended | Edition, release, or dataset version |
| acquired_at | ISO-8601 | yes | Import timestamp |
| content_sha256 | hex string | yes | Hash of exact stored UTF-8 text bytes |
| dataset_version | string | yes | Corpus release identifier |

## Source registry
A source record should include source_id, source_name, source_type, author_or_translator, publisher, edition, version, language, license_name, license_url, rights_status, allowed_uses, required_attribution, restrictions, terms_reviewed_at, reviewed_by, source_url, snapshot_url_or_id, and snapshot_sha256.

## Quran locator
Quran records require surah_number (1–114), ayah_number (valid for that surah), edition_id, and script_style for Arabic text. Translation records additionally reference the corresponding Arabic ayah and identify translator/publisher edition.

## Hadith locator and grading
Hadith records require collection, edition_id, and edition-specific hadith_number; add book, chapter, volume, page, and isnad when available.
Grading is an array of assertions. Each assertion includes grade, authority, work_or_edition, locator, assertion_source, and notes. Do not use one unqualified authenticity string. Preserve multiple assertions when authorities differ.

## Provenance and relationships
- Translation records point to the underlying Quran ayah or hadith record; they do not replace it.
- Tafsir/commentary records point to the passage(s) they explain.
- Topic summaries point to one or more supporting records and retain their own author/reviewer.
- Store source text separately from normalized/search text. Normalization must never overwrite source text.
- Corrections create a new record version or revision event; retain prior content hash and change reason.

## Publication gate
A record is eligible for the verified corpus only when:
1. its source exists in the source registry;
2. rights status is approved or an explicitly enforced restricted status;
3. required locator and attribution fields are present;
4. source text checksum matches the imported snapshot;
5. structural/reference validation passes;
6. required human review is complete for its record type.

Assess the current repository and production database against this contract before proposing any schema migration.
