# Phase 2.7 — Tanzil Simple 1.1 Snapshot Structural Verification

**Verification date:** 2026-12-10  
**Artifact supplied:** `quran-simple.txt` (conversation upload)  
**Artifact committed to repository:** No — provenance has not been independently authenticated, so the original file remains quarantined outside the application corpus.

## Result

| Check | Result |
|---|---:|
| Exact uploaded bytes | 1,353,105 |
| SHA-256 | `c8c2ea9e004cf3f4b7afc5ba00de859556f4ed09bd9cf5d1bc79e877406ef678` |
| Strict UTF-8 decode | PASS |
| Pipe-delimited records | 6,236 |
| Surahs represented | 114 |
| Expected complete locator sequence | PASS |
| First / last locator | 1:1 / 114:6 |
| Duplicate locators | 0 |
| Empty Arabic text | 0 |
| Arabic Unicode present | PASS |
| Embedded copyright/license comment block | Present (28 comment lines) |
| Edition detected from embedded notice | **Simple 1.1** |

The read-only verifier reports **PASS** with zero structural errors and zero warnings. It skips blank/comment lines when parsing records and does not modify the artifact.

## Important scope and open gates

1. This is the **Simple** edition, not the previously proposed Uthmani edition.
2. The file's embedded notice claims Tanzil Project, Simple 1.1, Copyright (C) 2007-2026 Tanzil Project, and Creative Commons Attribution 3.0. An embedded notice does **not** authenticate where the uploaded bytes came from.
3. The original download URL, exact download timestamp, and independent official-source byte comparison were not supplied. Provenance remains `unverified_user_upload`.
4. No independent qira'at/rasm or scholarly textual review has been performed.
5. No hadith source acquisition, matn/grading verification, or scholarly hadith review is completed by this Quran-file check.
6. The artifact has **not** been imported into the application JSON, Neon, or production.
7. Preserve the exact original bytes and complete upstream notice. Do not normalize or edit this source file; any search-normalized derivative must be stored separately and clearly labeled.

## Reproduction

```bash
python scripts/verify_tanzil_text.py /path/to/quran-simple.txt --json
python -m unittest discover -s tests -v
```

The validator checks strict UTF-8, record syntax, Arabic Unicode, valid per-surah ayah ranges, exact complete locator ordering/counts, duplicates, and detectable embedded notice. It does **not** certify textual authenticity, source provenance, license compliance, or scholarly correctness.

**Gate status:** structural verification PASS; source provenance, rights sign-off, scholarly review, and hadith corpus work remain OPEN. Phase 2 is therefore **not complete**.
