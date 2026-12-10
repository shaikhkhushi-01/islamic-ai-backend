# Phase 2.7 — Tanzil Arabic Quran Snapshot Acquisition Record

## Decision

Tanzil Quran Text (Uthmani, version 1.1) is the first candidate for a verbatim Arabic-text snapshot. Tanzil's own published terms permit copying and distributing verbatim copies and use in websites/applications when the source is clearly attributed, a link to Tanzil is provided, and the complete copyright notice is retained. **The text must not be changed.**

Official evidence:
- Download page: https://tanzil.net/pub/download/index.php
- Text license: https://tanzil.net/docs/Text_License

This is a restricted-exact-use source, not an unrestricted dataset. The original bytes must be preserved. Any search-normalized representation must be a separate derivative and must never replace or be presented as the canonical source text.

## Acquisition status (honest record)

- Source candidate: Tanzil Quran Text, Uthmani 1.1.
- Rights review: published terms reviewed; verbatim-only use with attribution and notice.
- Actual artifact downloaded into this repository: **NO**.
- SHA-256 of an acquired official artifact: **NOT AVAILABLE**.
- Verse/ayah count verified from an acquired artifact: **NOT AVAILABLE**.
- Scholarly review: **NOT PERFORMED**.
- Production/Neon import: **NOT PERFORMED**.

The official download page presents format/options and requires the downloader to agree to its terms. This repository workflow does not simulate that click-through or claim a download that has not occurred. A project maintainer must obtain the file directly from the official download page and retain the unmodified original.

## Maintainer acquisition checklist

1. Open the official Tanzil download page and review the current terms before accepting.
2. Select the Uthmani script/edition and record every selected option (pause marks, sajdah signs, rub-el-hizb signs, superscript alefs/tatweel) because options affect the byte artifact and its identity.
3. Download the original file directly from Tanzil. Do not copy it from a third-party mirror.
4. Preserve the downloaded bytes unchanged in a private/local intake directory; do not commit the file until its distribution and repository publication implications have been reviewed.
5. Record the exact release, selected options, retrieval timestamp, official download URL, and complete required attribution notice in a sidecar acquisition manifest.
6. Calculate SHA-256 over the original file bytes and populate the manifest. Never calculate the checksum from a reformatted or newline-converted copy.
7. Run the existing snapshot verifier:
   `python scripts/verify_corpus_snapshot.py --artifact <local-file> --manifest <manifest.json> --json`
8. If the result is quarantined, do not ingest. Resolve metadata, encoding, hash, or rights issues first.
9. Independently validate the 114-surah / 6,236-ayah structure against an authoritative edition reference without editing the source text.
10. Keep canonical text, any derived search-normalized text, and translation records in separate fields/artifacts. Record a derivation script/version and checksum for every derivative.
11. Obtain scholarly review before marking the dataset scholarly verified or using it as a gold evaluation corpus.
12. Only after these gates, propose a separate data PR. Production database ingestion requires its own backup, migration plan, and explicit review.

## Required manifest fields

Use `data/acquisition_manifest.schema.json`. For this restricted source:
- `source_id`: `quran-tanzil-uthmani-1.1`
- `rights_decision`: `restricted_exact_use`
- `transformed`: `false`
- `terms_evidence`: the official Tanzil text-license URL
- `attribution`: the complete notice required by Tanzil, not a shortened paraphrase

Do not fill unknown values with guessed version numbers, timestamps, checksums, reviewers, or counts.

## Acceptance criteria

This milestone is **not complete** until an actual official artifact and non-placeholder manifest are available, the verifier passes, source notice is preserved, structural checks are documented, and scholarly review status is explicitly recorded. A passing technical verifier alone does not establish Qur'anic textual authenticity or scholarly approval.

## Safety boundaries

No application JSON corpus, Neon database, Render service, or production records are changed by this runbook. No Hadith or translation data is acquired under this milestone. Their rights and source-specific conditions require separate reviews.
