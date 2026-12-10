# Phase 2.5 — Source Registry and Acquisition Decision

Reviewed: 2026-12-10  
Machine-readable register: `data/source_registry.json`

## Decisions

### Quran Arabic — Tanzil
**Status: restricted; conditionally usable for exact verbatim text.**

Tanzil's own terms permit verbatim copying and distribution, and use in websites/apps, when the source is clearly indicated, linked to Tanzil, and the complete required copyright notice is retained. Changing the text is not allowed. Before import, record exact release, download timestamp and SHA-256. Keep canonical source bytes unchanged; any search-normalized form must be a separate derived field. Re-check terms at acquisition. citeturn764523view0

### Quran translations — Quran.com / Quran Foundation
**Status: permission_required for a persistent local research corpus.**

Quran.com says permissions for specific translations belong to their authors, not automatically to Quran.com; obtain permission from each author/publisher. citeturn764523view4

The current Quran Foundation developer terms permit display inside a compliant end-user application but restrict scraping/indexing outside API responses, storage beyond one week unless expressly permitted, and ML use without written consent. This is not blanket permission for a persistent offline corpus or model-training dataset. The registry therefore marks it permission_required for corpus ingestion. citeturn764523view1turn831541view0

### Hadith — Sunnah.com
**Status: permission_required for bulk corpus ingestion.**

Sunnah.com prohibits scraping and mass reproduction of entire books/collections. It offers API access with a key and says an offline dump is not yet available. Its own notes explain that English and Arabic numbering can differ and that grade decisions are attributed to named scholars/organizations; preserve those distinctions instead of treating one number or grade as universal. citeturn831541view1turn764523view3

### Hadith — HadeethEnc
**Status: permission_required pending capture and review of current official terms.**

A candidate source only. Do not ingest until its current official terms, exact dataset release/language, attribution, modification rules and update obligations are archived and reviewed.

## Required acquisition evidence for every snapshot
- Exact source and edition identifier, language and release.
- Direct endpoint/download URL and retrieval timestamp.
- SHA-256 of raw artifact.
- Archived terms/license and review date.
- Allowed/prohibited operations, required attribution and restrictions.
- Reviewer, approval decision and next review date.

## Scope and safeguards
This milestone only registers sources and rights decisions. It does not download or ingest scripture, alter the 39 Quran / 5 Hadith starter records, inspect Neon production rows, or infer hadith grading. Any source marked `permission_required` remains blocked from ingestion until its gate is satisfied.

The registry is a technical project control, not legal advice; unclear or commercial-use rights require direct permission and appropriate legal review.
