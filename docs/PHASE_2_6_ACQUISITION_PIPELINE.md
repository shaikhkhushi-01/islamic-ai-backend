# Phase 2.6 — Acquisition and Verification Pipeline

## Safety model

This milestone adds a **local, offline, read-only snapshot gate**. It does not download from providers, scrape websites, import rows into the application database, or alter a source artifact. Sources marked `permission_required`, `unknown`, or `rejected` are blocked. Only registry entries with `approved` or `restricted` rights status can pass the rights gate, and restricted use still requires an explicit `restricted_exact_use` decision in the acquisition manifest.

## Workflow

1. Review the exact source edition and current license/permission terms.
2. Add/update the source registry entry with edition, version, rights status and required attribution.
3. Acquire the source only through an allowed official download/API route.
4. Save the original response bytes unchanged outside the production corpus.
5. Create a manifest containing source ID, exact edition/version, language, acquisition timestamp, SHA-256, attribution, terms evidence, reviewer and rights decision.
6. Run the verifier:
   ```bash
   python scripts/verify_corpus_snapshot.py --artifact path/to/source.txt --manifest path/to/manifest.json --json
   ```
7. A `QUARANTINED` result must not be ingested. Resolve every error and re-run.
8. `APPROVED_FOR_REVIEW` only means the technical/rights manifest checks passed. It is **not** scholarly verification or automatic production approval.
9. Perform source-level and, where required, expert review; then create a versioned normalized derivative separately while retaining the immutable original snapshot and checksum.

## Manifest example

The manifest is a sidecar file kept with the acquired artifact (not embedded in or appended to scripture text):

```json
{
  "snapshot_id": "tanzil-uthmani-release-id-YYYYMMDD",
  "source_id": "quran-tanzil-uthmani-1.1",
  "source_url": "https://tanzil.net/",
  "source_version": "exact release identifier",
  "language": "ar",
  "acquired_at": "2026-12-10T12:00:00Z",
  "sha256": "<64 lowercase hex characters of original artifact bytes>",
  "attribution": "Complete attribution notice required by source",
  "terms_evidence": "https://tanzil.net/docs/Text_License",
  "reviewed_by": "reviewer role/name",
  "rights_decision": "restricted_exact_use",
  "transformed": false
}
```

Do not use placeholder values in an actual acquisition manifest. The verifier checks the hash against raw bytes, strict UTF-8, Arabic Unicode presence for `language=ar`, registry rights gate, attribution evidence and required metadata. HTTPS is not fetched and link contents are not certified.

## Quarantine

The verifier reports `QUARANTINED` and exits non-zero on failure. It does not move or delete the file: the operator must keep the artifact in a separate quarantine location and must not import it. This avoids accidental destructive operations.

## Explicit limitations

- No live network acquisition or license scraping.
- No claim that Arabic characters are linguistically correct or complete.
- No Qur'an verse coverage or Hadith authenticity grading is inferred.
- No Neon/production database access or migration.
- No dataset is considered verified merely because checksum and metadata checks pass.
