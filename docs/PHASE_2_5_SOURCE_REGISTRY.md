# Phase 2.5 — Source Registry and Acquisition Decision

Reviewed: 2026-12-10  
Registry data: `data/source_registry.json`

## Decisions

### Quran Arabic — Tanzil Uthmani
**Status: restricted, conditionally usable for exact verbatim text.**

Tanzil's own terms permit verbatim copying/distribution and use in websites/apps when the source is clearly attributed, linked to Tanzil, and its complete copyright notice is retained. Changing the source text is not allowed. Therefore:
- acquire a specific release and record its exact version, download timestamp and SHA-256;
- retain the downloaded bytes and full upstream notice;
- never normalize, transliterate, strip diacritics or otherwise change the canonical source-text field;
- any search-normalized representation must be stored separately and labelled derived;
- re-check the terms at acquisition.

Sources: [Tanzil text license](https://tanzil.net/docs/Text_License), [Tanzil download page](https://tanzil.net/pub/download/v1.0/).

### Quran translations
**Status: permission_required, translation-by-translation.**

Do not bulk-import translations merely because they are visible on Quran.com or an API. Quran.com has stated that translation permissions belong to the relevant authors/publishers, not automatically to Quran.com. Quran Foundation's current developer terms restrict redistribution of raw API data and impose conditions on website synchronization; API access is not a blanket dataset license.

Sources: [Quran.com content-use guidance](https://quran.zendesk.com/hc/en-us/articles/115003652132-Using-content-from-Quran-com), [Quran Foundation Developer Terms](https://api-docs.quran.com/legal/developer-terms/), [Quran Foundation API updates](https://api-docs.quran.com/docs/updates/).

### Hadith — Sunnah.com
**Status: permission_required for corpus ingestion.**

Sunnah.com explicitly prohibits scraping and mass reproduction of whole collections. Its developer page offers API access by key and says an offline dump is not yet available. We must request API access and obtain clarification of private local indexing/snapshot rights before any bulk acquisition. Keep its collection/edition-specific numbering and grading attribution when used as a reference.

Sources: [Sunnah.com reproduction and numbering notes](https://sunnah.com/about), [Sunnah.com developer/API page](https://sunnah.com/developers).

### Hadith — HadeethEnc
**Status: permission_required pending direct capture of current official terms.**

This is a promising candidate because published descriptions of its terms indicate unchanged republication with source credit and version attribution may be allowed. However, we will not rely on third-party summaries as the legal basis for ingestion. Before import, archive and review the current official terms directly, capture the exact dataset release/language and all obligations (no modification, attribution, version notice, update notifications and display restrictions).

Official entry point: [HadeethEnc](https://hadeethenc.com/).

## Acquisition checklist (required for every snapshot)

- Exact source and edition identifier
- Exact version/release and language
- Direct download/API endpoint and acquisition timestamp
- SHA-256 of the raw downloaded artifact
- Archived copy or stable evidence of the terms reviewed
- Rights status and allowed/prohibited operations
- Complete required attribution/copyright notice
- Source-specific update obligations and next review date
- Reviewer and approval decision

## What this milestone does not do

- It does not download or ingest religious texts.
- It does not claim permission where terms are unclear.
- It does not change the current 39 Quran / 5 Hadith records.
- It does not verify the live Neon database.
- It does not claim hadith grading or scholarly verification.

The machine-readable registry is the authoritative project register; this document explains the decisions. Any source with `permission_required` must remain outside the ingestion pipeline until the gate is satisfied.
