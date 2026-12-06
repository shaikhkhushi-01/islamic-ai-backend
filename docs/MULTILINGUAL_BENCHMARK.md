# Multilingual benchmark seed

This is a **seed set for reviewer preparation**, not a scored gold benchmark. It contains 15 draft questions across English, Arabic and Urdu: 12 in-domain topical prompts and 3 out-of-domain controls.

## Validation

Run:

```bash
python -m scripts.validate_multilingual_benchmark evaluation/multilingual_seed.jsonl
python -m pytest -q tests/test_multilingual_benchmark.py
```

## Before scoring

- Have at least two qualified reviewers independently verify each question's expected source IDs, answerability, required/prohibited claims and language quality.
- Confirm Arabic/Urdu phrasing with fluent reviewers; machine-generated or translated wording is not assumed natural.
- Resolve reviewer disagreements and change status to `approved` or `adjudicated`.
- Record reviewer credentials/roles in the private study log; do not publish personal details.
- Freeze the corpus and benchmark version before evaluating.
- Do not report scores using pending rows. This seed has no gold source IDs and cannot establish model accuracy.

## Current limitations

The examples intentionally cover only four topics plus out-of-domain controls. They are not representative of Islamic scholarship, legal diversity, dialect variation or the full Quran/Hadith corpus. Expand topic coverage and include ambiguous, misspelled, transliterated and genuinely unanswerable prompts before a research claim.
