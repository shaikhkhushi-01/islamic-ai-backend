# Phase 2.8 — Hadith acquisition and human-review protocol

**Status:** pilot review workflow prepared; no new hadith text imported into the production corpus.  
**Human sign-off:** pending. Automated/source cross-checks are not a substitute for a qualified hadith scholar.

## Source route and rights gate

The HadeethEnc home page provides downloadable language-specific files and publishes conditions for re-publication: no modification/addition/deletion; clearly identify publisher and source; state the version number; retain transcript information; notify HadeethEnc about translation notes; keep translations updated to the latest issued version; and do not place inappropriate ads alongside hadith content.

The inspected entry **HadeethEnc ID 4560** has an English translation and Arabic matn, labels the report **Authentic / Agreed upon**, and cites **Sahih Muslim 1907**. Its inspected page did not expose a translation version number. Therefore this pilot is a metadata-only review task: do not copy its translation into the app until the exact edition/version and transcript metadata are captured and all publisher conditions can be met.

## Pilot case

- Review ID: `hadith-human-001`
- Candidate: HadeethEnc entry 4560
- Publisher page: https://hadeethenc.com/en/browse/hadith/4560
- Cross-reference: Sahih al-Bukhari 1 (https://sunnah.com/bukhari:1)
- Cross-reference: Sahih Muslim 1907a (https://sunnah.com/muslim:1907a); also inspect variant 1907b (https://sunnah.com/muslim:1907b) separately
- Companion narrator shown by the publisher page: Umar ibn al-Khattab
- Publisher classification shown on page: Authentic / Agreed upon
- Arabic matn and English translation are present on the source page; no text has been copied into this repository review task.
- Exact HadeethEnc translation version: **not captured — publication blocked**.

## Human-review protocol

At least one qualified hadith reviewer must assess the source identity, collection cross-reference, narrator attribution, matn correspondence, and publisher's grading statement. A separate Arabic/translation reviewer should check the Arabic text and English rendering if the translation is to be republished. Record each reviewer's name or approved reviewer ID, qualifications/role, date, verdict, notes, and the exact source/version reviewed.

Allowed verdicts:
- `approved`: reviewer explicitly accepts the reviewed fields.
- `needs_correction`: reviewer identifies a fixable issue; do not publish.
- `rejected`: source/attribution/text is unreliable for this use; do not publish.
- `inconclusive`: evidence insufficient; do not publish.

No reviewer identity or verdict may be fabricated. A developer/AI structural check is not a scholarly review.

## Human test questions for pilot case

1. Does the publisher's source entry identify Umar ibn al-Khattab as the Companion narrator?
2. Does the source page label the narration Authentic / Agreed upon?
3. Does the source page identify Sahih Muslim 1907 and mention a parallel Bukhari wording?
4. Sunnah.com currently distinguishes Sahih Muslim 1907a and 1907b. Which variant corresponds to the HadeethEnc entry's generic 'Sahih Muslim 1907' cross-reference? Are the chains and wording variants kept distinct? Do not merge them into one record.
5. Is the English wording a translation of the displayed Arabic matn without adding a materially new claim?
6. Is the exact translation version and transcript metadata available, and can all seven HadeethEnc republication conditions be met?

Questions 1–3 are observable from the HadeethEnc page. Sunnah.com Bukhari 1 and Muslim 1907a pages have been inspected and display Umar ibn al-Khattab and the core intention/migration report; Muslim 1907b is a separate alternate-chain page and must not be collapsed into 1907a. The publisher's generic Muslim 1907 reference still needs a qualified reviewer to resolve. Questions 4–6 require source comparison, qualified human review and rights/edition evidence. Do not infer a PASS from the page's own grade label alone.

## Release gates

- Source URL, exact entry ID, publisher, language, edition/version, retrieval date and checksum of any downloaded artifact recorded.
- Publisher terms and required attribution/transcript notice retained.
- Arabic matn, narrator, collection reference, numbering and publisher grade checked against primary collection references.
- Translation version and update/notification obligations operational.
- Qualified reviewer verdict recorded; no open critical issue.
- Automated corpus validator passes.
- Only then may a reviewed record be proposed for the research corpus; production ingestion requires a separate approval.

## Current pilot status

`awaiting_human_review`. The source page and basic metadata have been inspected. No human scholarly review has been performed, no HadeethEnc translation version was captured, no content text was imported, and no production/Neon data was changed.

## Preliminary human QA session (not scholarly sign-off)
A project operator can perform this source-consistency check, but their answers must not be recorded as a hadith scholar's authentication unless the reviewer has relevant qualifications:
- Confirm HadeethEnc page narrator: Umar ibn al-Khattab.
- Confirm HadeethEnc page label: Authentic / Agreed upon (publisher's own grade claim).
- Confirm Sahih al-Bukhari 1 page narrator: Umar ibn al-Khattab and the same broad intention/migration subject.
- Confirm Sahih Muslim current page 1907a has Umar ibn al-Khattab; inspect 1907b as a distinct variant.
- Flag the numbering mismatch for qualified resolution; don't mark fully verified until resolved.
