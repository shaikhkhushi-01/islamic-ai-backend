"""Export pending benchmark cases to a reviewer-friendly CSV worksheet."""
import argparse
import csv
from pathlib import Path

from scripts.validate_multilingual_benchmark import load_and_validate

FIELDS = [
    "id", "question", "language", "script", "query_type",
    "suggested_expected_source_ids", "suggested_acceptable_source_ids",
    "reviewer_expected_source_ids", "reviewer_acceptable_source_ids",
    "should_abstain", "required_claims", "prohibited_claims",
    "language_quality_ok", "source_verified", "reviewer_id",
    "review_status", "review_notes",
]


def export_review_sheet(benchmark_path, output_path):
    rows = load_and_validate(benchmark_path)
    with Path(output_path).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "id": row["id"],
                "question": row["question"],
                "language": row["language"],
                "script": row["script"],
                "query_type": row["query_type"],
                "suggested_expected_source_ids": ";".join(row["expected_source_ids"]),
                "suggested_acceptable_source_ids": ";".join(row["acceptable_source_ids"]),
                "reviewer_expected_source_ids": "",
                "reviewer_acceptable_source_ids": "",
                "should_abstain": str(row["should_abstain"]).lower(),
                "required_claims": ";".join(row["required_claims"]),
                "prohibited_claims": ";".join(row["prohibited_claims"]),
                "language_quality_ok": "",
                "source_verified": "",
                "reviewer_id": "",
                "review_status": "pending",
                "review_notes": row["ambiguity_notes"],
            })
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", default="evaluation/multilingual_seed.jsonl")
    parser.add_argument("--output", default="evaluation/reviewer_worksheet.csv")
    args = parser.parse_args()
    count = export_review_sheet(args.benchmark, args.output)
    print(f"Exported {count} cases for human review to {args.output}")
