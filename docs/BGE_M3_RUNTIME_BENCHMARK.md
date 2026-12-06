# BGE-M3 dense runtime benchmark

Install optional dependencies in an isolated research environment:

```bash
pip install -r requirements.txt
pip install -r requirements-embeddings.txt
```

Prepare JSONL inputs.

Documents require `chunk_id` and `text`; `reference` and `source_url` are recommended. Queries require `id` and `question`; include `language`, `expected_source_ids`, and `should_abstain` when available.

Run:

```bash
python -m evaluation.run_dense_benchmark --documents evaluation/documents.jsonl --queries evaluation/queries.jsonl --output results/bge_m3_dense.jsonl --device cpu
```

The runner writes one result JSONL plus a metadata JSON file containing model name, environment, index-build time and query latency summary. It does not download weights until the encoder is instantiated.

## Important

- First run downloads model weights; plan disk/network and RAM/VRAM accordingly.
- CPU execution may be slow. Do not run the model inside the production API process.
- Use the exact same frozen documents and queries for lexical, dense and hybrid comparisons.
- Quality scores are meaningful only after benchmark rows have approved/adjudicated gold source IDs. Pending seed examples must not be scored.
- Similarity thresholds require validation on a held-out set; the default `-1` disables threshold-based abstention.
- Runtime numbers depend on hardware, batch size, model version and cache state. Report the environment and avoid generalizing from a single run.
