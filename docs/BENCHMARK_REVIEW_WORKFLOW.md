# Human-review worksheet workflow

Generate a CSV worksheet from the multilingual seed:

```bash
python -m scripts.export_benchmark_review_sheet --benchmark evaluation/multilingual_seed.jsonl --output evaluation/reviewer_worksheet.csv
```

The worksheet provides fields for reviewers to independently label relevant source IDs, acceptable alternatives, abstention, required/prohibited claims, language quality and source verification.

## Review safeguards

- The export is a worksheet only; it does not write labels back into the benchmark.
- Keep the original JSONL as the versioned source of truth.
- Reviewers should independently identify source IDs and verify the linked primary source, not copy suggestions blindly.
- Arabic and Urdu wording needs fluent-language review; Islamic content and source interpretation need qualified subject-matter review.
- Resolve disagreements through documented adjudication before changing JSONL review status.
- Do not score pending rows or treat this seed as representative of all Islamic questions.
