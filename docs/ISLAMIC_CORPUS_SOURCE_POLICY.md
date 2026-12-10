# Islamic Corpus Source and Licensing Policy

Status: Phase 2 draft. Source-by-source rights review is required before ingestion.

## 1. Non-negotiable principles
1. Keep Arabic Quran text, translation of its meaning, tafsir, and AI-generated explanation as distinct record types.
2. Keep verbatim hadith matn, translation, paraphrase, summary, and scholarly explanation distinct.
3. Never infer authenticity, legal status, or scholarly consensus from popularity, a website label, or an LLM response.
4. Every imported record needs a traceable source, edition/version, stable locator, acquisition date, and rights status.
5. Public accessibility is not permission to bulk-copy, store, redistribute, or commercially use content.
6. Never silently edit source text. Corrections require a new reviewed version and an audit trail.
7. Expose scholarly disagreement and uncertainty instead of flattening it.

## 2. Source tiers

### Tier A — primary text / publisher-authorized material
Preferred for ingestion:
- Quran Arabic text from a source with an explicit compatible license and stable version. Tanzil's published license allows verbatim copying with attribution and link-back, and prohibits changing the text. Retain its complete required copyright notice. Terms: https://tanzil.net/docs/Text_License
- Quran translations only from the translator/publisher or authorized distributor whose terms explicitly permit this project's intended storage and display. Record translator, publisher, edition, language, and exact license/permission.
- Hadith text from an identifiable published collection/edition or authorized provider. Record collection, book/chapter where available, hadith number as printed in that edition, edition/publisher, translator, and any supplied grading with its named authority.
- Scholarly works from the author/publisher or a source with explicit reuse permission.

### Tier B — reputable secondary scholarship
May be used for discovery and cross-checking. Ingestion requires named author/editor, publication details, rights clearance, and review. Secondary material must never be relabeled as primary scripture.

### Tier C — discovery only / not ingestible by default
Search snippets, social posts, forums, unattributed quote sites, user-generated collections, scraped aggregators, and AI-generated content. These may guide reviewers to primary sources but cannot independently establish wording, attribution, grading, or rights.

## 3. Source-specific requirements

### Quran
- Stable reference: surah number/name and ayah number.
- Preserve Arabic exactly as supplied by the chosen edition; retain script/orthography and edition metadata.
- Store translations separately and link them to the ayah. Record translator(s), publisher, edition/version, language, and license.
- Label explanatory rendering as paraphrase or tafsir, never as a direct translation.
- Keep required attribution and copyright notice. Tanzil text must remain verbatim under its published terms.

### Hadith
- Required locator: collection and edition-specific hadith number; add book/chapter and volume/page when available.
- Preserve Arabic matn and isnad separately when supplied. Never fabricate a chain.
- Store translation and translator separately from Arabic.
- Store grading as a structured assertion: grade, grading authority/scholar, cited work/edition, locator, and whether source-supplied or independently reviewed.
- Different numbering systems and grading judgments remain distinct; do not overwrite one edition's locator with another.
- If grading is absent or disputed, mark unknown/disputed and explain. Never infer sahih from collection name alone.

### Tafsir, fiqh, seerah, and topical explanations
- Record author/scholar, title, publisher, edition, volume/page or section, language, and rights.
- Fiqh records identify the school/tradition or explicitly state comparative/general. Preserve disagreement and conditions.
- Distinguish a scholar's quotation from a project-written summary.
- Project-written summaries are marked editorial_summary, name the reviewer, and link to underlying sources.

## 4. Rights and licensing gate
Each source/edition must have one status:
- approved: documented license/permission allows this exact use;
- restricted: usable only under stated limits; enforce those limits;
- permission_required: do not ingest until written permission is obtained;
- unknown: do not ingest;
- rejected: prohibited or incompatible.

A URL alone is not a license. Record the terms reviewed, review date, reviewer, allowed operations (store, transform, display, redistribute, commercial use), required attribution, and restrictions. Seek legal review before commercial distribution where rights are unclear.

## 5. Editorial and verification workflow
1. Register source and rights before importing records.
2. Import into staging; retain raw source payload and checksum.
3. Validate identifiers, references, Unicode/Arabic integrity, and required metadata.
4. Compare text and locator against the cited edition; record reviewer and review date.
5. Separate transcription verification from theological/authenticity review.
6. Publish only records passing relevant checks. Quarantine uncertain records.
7. Version every dataset release and retain record-to-source provenance.

## 6. Exclusions
Do not ingest anonymous quotations, unsourced hadith, unattributed translations, scraped material with unclear rights, fabricated chains, AI-generated citations, or records whose exact reference cannot be established. Such content may be held in an internal review queue, never in the verified corpus.

## 7. Initial candidate source register
This is a review queue, not an approval list:
- Tanzil Quran text: terms documented at https://tanzil.net/docs/Text_License; use only verbatim with required attribution and notice.
- Quran translations: evaluate each translation's publisher/license independently; do not assume all translations on one platform share the same rights.
- Hadith: evaluate each collection edition and translation rights independently. Public availability does not authorize bulk copying.
- Tafsir/fiqh/seerah: prefer publisher-authorized editions or explicitly licensed scholarly sources.

No source is globally approved merely because another edition from the same website or publisher was approved.
