"""Compare retrieval result files on the same approved multilingual benchmark IDs.

Each result JSONL row must contain: id, language, expected_source_ids,
retrieved_source_ids, should_abstain, did_abstain.
Only approved/adjudicated benchmark IDs may be scored.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from evaluation.metrics import evaluate
from scripts.validate_multilingual_benchmark import load_and_validate


def load_results(path):
    rows = {}
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        required = {"id", "language", "expected_source_ids", "retrieved_source_ids", "should_abstain", "did_abstain"}
        missing = required - row.keys()
        if missing:
            raise ValueError(f"{path}:{line_no}: missing fields {sorted(missing)}")
        if row["id"] in rows:
            raise ValueError(f"{path}:{line_no}: duplicate result id {row['id']}")
        rows[row["id"]] = row
    return rows


def compare(benchmark_path, result_paths, k=5):
    benchmark = load_and_validate(benchmark_path)
    approved = {
        row["id"]: row for row in benchmark
        if row["review_status"] in {"approved", "adjudicated"}
    }
    if not approved:
        raise ValueError("No approved/adjudicated benchmark rows; refusing to score pending labels")
    systems = {}
    for path in result_paths:
        results = load_results(path)
        if set(results) != set(approved):
            missing = sorted(set(approved) - set(results))
            extra = sorted(set(results) - set(approved))
            raise ValueError(f"{path}: result IDs must exactly match approved benchmark; missing={missing}, extra={extra}")
        rows = []
        by_language = defaultdict(list)
        for case_id, gold in approved.items():
            result = results[case_id]
            if result["language"] != gold["language"]:
                raise ValueError(f"{path}: language mismatch for {case_id}")
            if result["should_abstain"] != gold["should_abstain"]:
                raise ValueError(f"{path}: should_abstain mismatch for {case_id}")
            rows.append(result)
            by_language[gold["language"]].append(result)
        systems[Path(path).stem] = {
            "overall": evaluate(rows, k=k),
            "by_language": {lang: evaluate(group, k=k) for lang, group in sorted(by_language.items())},
        }
    return {"k": k, "approved_examples": len(approved), "systems": systems}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", default="evaluation/multilingual_seed.jsonl")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("results", nargs="+", help="System result JSONL files")
    args = parser.parse_args()
    if args.k <= 0:
        parser.error("--k must be positive")
    print(json.dumps(compare(args.benchmark, args.results, args.k), indent=2))
