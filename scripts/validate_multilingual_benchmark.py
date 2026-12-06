"""Validate the multilingual seed benchmark without scoring unreviewed examples."""
import json
from pathlib import Path

REQUIRED = {
    "id", "question", "language", "script", "query_type",
    "expected_source_ids", "acceptable_source_ids", "should_abstain",
    "required_claims", "prohibited_claims", "ambiguity_notes",
    "review_status", "reviewer_ids",
}
VALID_TYPES = {"quran", "hadith", "knowledge", "out_of_domain", "ambiguous"}
VALID_LANGUAGES = {"en", "ar", "ur"}


def load_and_validate(path):
    rows = []
    seen = set()
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        missing = REQUIRED - row.keys()
        if missing:
            raise ValueError(f"line {line_number}: missing fields {sorted(missing)}")
        if row["id"] in seen:
            raise ValueError(f"line {line_number}: duplicate id {row['id']}")
        seen.add(row["id"])
        if row["query_type"] not in VALID_TYPES:
            raise ValueError(f"line {line_number}: invalid query_type")
        if row["language"] not in VALID_LANGUAGES:
            raise ValueError(f"line {line_number}: unsupported language")
        if row["review_status"] not in {"pending", "approved", "adjudicated"}:
            raise ValueError(f"line {line_number}: invalid review_status")
        if not isinstance(row["expected_source_ids"], list) or not isinstance(row["acceptable_source_ids"], list):
            raise ValueError(f"line {line_number}: source IDs must be lists")
        if row["review_status"] == "pending" and (row["expected_source_ids"] or row["acceptable_source_ids"]):
            raise ValueError(f"line {line_number}: pending rows cannot assert gold source IDs")
        rows.append(row)
    return rows


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="evaluation/multilingual_seed.jsonl")
    args = parser.parse_args()
    records = load_and_validate(args.path)
    print(f"Validated {len(records)} records; {sum(r['review_status'] == 'pending' for r in records)} pending review.")
