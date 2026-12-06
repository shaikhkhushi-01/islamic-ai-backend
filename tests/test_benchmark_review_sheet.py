import csv

from scripts.export_benchmark_review_sheet import export_review_sheet


def test_exports_all_seed_cases_with_unfilled_review_fields(tmp_path):
    output = tmp_path / "review.csv"
    count = export_review_sheet("evaluation/multilingual_seed.jsonl", output)
    assert count == 15
    with output.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 15
    assert {row["language"] for row in rows} == {"en", "ar", "ur"}
    assert all(row["review_status"] == "pending" for row in rows)
    assert all(row["reviewer_expected_source_ids"] == "" for row in rows)
    assert all(row["reviewer_id"] == "" for row in rows)


def test_export_does_not_overwrite_source_benchmark(tmp_path):
    output = tmp_path / "worksheet.csv"
    export_review_sheet("evaluation/multilingual_seed.jsonl", output)
    assert output.exists()
    assert (tmp_path / "multilingual_seed.jsonl").exists() is False
