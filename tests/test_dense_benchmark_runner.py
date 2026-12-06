import json
import sys
import types

import pytest

from evaluation import run_dense_benchmark


class FakeEncoder:
    def __init__(self, model_name, device=None):
        self.model_name = model_name
        self.device = device

    def encode(self, texts):
        vectors = []
        for text in texts:
            lowered = text.lower()
            vectors.append([1.0, 0.0] if "patience" in lowered or "sabr" in lowered else [0.0, 1.0])
        return vectors


def test_runner_writes_retrieval_results_and_runtime_metadata(tmp_path, monkeypatch):
    monkeypatch.setattr(run_dense_benchmark, "BgeM3Encoder", FakeEncoder)
    docs = tmp_path / "docs.jsonl"
    queries = tmp_path / "queries.jsonl"
    output = tmp_path / "out.jsonl"
    docs.write_text(
        json.dumps({"chunk_id": "q-1", "reference": "Qur'an 2:153", "text": "patience sabr"}) + "\n"
        + json.dumps({"chunk_id": "q-2", "reference": "Qur'an 17:23", "text": "parents kindness"}) + "\n",
        encoding="utf-8",
    )
    queries.write_text(json.dumps({
        "id": "en-sabr", "question": "patience", "language": "en",
        "expected_source_ids": ["Qur'an 2:153"], "should_abstain": False,
    }) + "\n", encoding="utf-8")

    metadata = run_dense_benchmark.run(
        docs, queries, output, model_name="fake", device="cpu", top_k=2, min_score=-1.0
    )
    result = json.loads(output.read_text(encoding="utf-8").splitlines()[0])
    assert result["retrieved_source_ids"][0] == "Qur'an 2:153"
    assert result["did_abstain"] is False
    assert metadata["queries"] == 1
    assert output.with_suffix(".jsonl.metadata.json").exists()


def test_runner_rejects_empty_documents(tmp_path):
    docs = tmp_path / "docs.jsonl"
    queries = tmp_path / "queries.jsonl"
    docs.write_text("", encoding="utf-8")
    queries.write_text('{"id":"q","question":"test"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="at least one document"):
        run_dense_benchmark.run(docs, queries, tmp_path / "out.jsonl",
                                model_name="unused", device="cpu", top_k=5, min_score=-1.0)
