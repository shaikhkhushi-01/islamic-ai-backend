"""Run BGE-M3 dense retrieval and record reproducible per-query latency.

Input documents JSONL: chunk_id, text, plus optional reference/source_url.
Input queries JSONL: id, question, language, expected_source_ids, should_abstain.
This runner records retrieval outputs and runtime metadata; it does not label data
or claim quality gains. Use approved labels for evaluation/compare_runs.py.
"""
import argparse
import json
import platform
import statistics
import time
from pathlib import Path

from services.bge_m3_encoder import BgeM3Encoder
from services.dense_retrieval import DenseRetriever


def read_jsonl(path):
    rows = []
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    return rows


def run(documents_path, queries_path, output_path, *, model_name, device, top_k, min_score):
    documents = read_jsonl(documents_path)
    queries = read_jsonl(queries_path)
    if not documents:
        raise ValueError("documents file must contain at least one document")
    if not queries:
        raise ValueError("queries file must contain at least one query")
    for index, document in enumerate(documents, 1):
        if not document.get("chunk_id") or not isinstance(document.get("text"), str):
            raise ValueError(f"document {index} requires chunk_id and text")
    for index, query in enumerate(queries, 1):
        if not query.get("id") or not isinstance(query.get("question"), str):
            raise ValueError(f"query {index} requires id and question")

    encoder = BgeM3Encoder(model_name=model_name, device=device)
    started = time.perf_counter()
    retriever = DenseRetriever(encoder, documents).build_index()
    index_seconds = time.perf_counter() - started

    results = []
    latencies = []
    for query in queries:
        started = time.perf_counter()
        hits = retriever.search(query["question"], limit=top_k, min_score=min_score)
        elapsed_ms = (time.perf_counter() - started) * 1000
        latencies.append(elapsed_ms)
        results.append({
            "id": query["id"],
            "language": query.get("language", "unknown"),
            "expected_source_ids": query.get("expected_source_ids", []),
            "retrieved_source_ids": [
                str(hit.get("reference") or hit.get("chunk_id")) for hit in hits
            ],
            "should_abstain": bool(query.get("should_abstain", False)),
            "did_abstain": not bool(hits),
            "latency_ms": round(elapsed_ms, 3),
            "hits": [
                {
                    "chunk_id": hit.get("chunk_id"),
                    "reference": hit.get("reference"),
                    "source_url": hit.get("source_url"),
                    "dense_score": round(hit["dense_score"], 6),
                }
                for hit in hits
            ],
        })

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in results),
        encoding="utf-8",
    )
    try:
        import sentence_transformers
        package_version = sentence_transformers.__version__
    except Exception:
        package_version = "unknown"
    metadata = {
        "model": model_name,
        "device_requested": device or "auto",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "sentence_transformers": package_version,
        "documents": len(documents),
        "queries": len(queries),
        "top_k": top_k,
        "min_score": min_score,
        "index_build_seconds": round(index_seconds, 4),
        "query_latency_ms": {
            "mean": round(statistics.mean(latencies), 3),
            "median": round(statistics.median(latencies), 3),
            "max": round(max(latencies), 3),
        },
        "results_file": str(output),
        "note": "Runtime measurements only; quality metrics require approved gold labels.",
    }
    output.with_suffix(output.suffix + ".metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--documents", required=True)
    parser.add_argument("--queries", required=True)
    parser.add_argument("--output", default="results/bge_m3_dense.jsonl")
    parser.add_argument("--model", default="BAAI/bge-m3")
    parser.add_argument("--device", default=None, help="e.g. cpu, cuda; default is model auto-selection")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--min-score", type=float, default=-1.0)
    args = parser.parse_args()
    if args.top_k <= 0:
        parser.error("--top-k must be positive")
    if not -1 <= args.min_score <= 1:
        parser.error("--min-score must be between -1 and 1")
    print(json.dumps(run(
        args.documents, args.queries, args.output,
        model_name=args.model, device=args.device,
        top_k=args.top_k, min_score=args.min_score,
    ), indent=2))
