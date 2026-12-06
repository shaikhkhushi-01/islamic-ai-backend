# Embedding model decision record

**Status:** Candidate selected for controlled experiments; not production-enabled.

## Candidate: BAAI/bge-m3

The official model card describes BGE-M3 as a multilingual embedding model supporting more than 100 languages, with dense, sparse and multi-vector retrieval modes. It reports 1,024-dimensional vectors and a maximum input length of 8,192 tokens. The model card lists an MIT license.

Primary references:
- Model card: https://huggingface.co/BAAI/bge-m3
- Implementation: https://github.com/FlagOpen/FlagEmbedding
- Paper: https://arxiv.org/abs/2402.03216

## Why evaluate it

- One candidate can be tested across English, Arabic and Urdu queries.
- Dense vectors can plug into the existing encoder-independent DenseRetriever.
- Its MIT model license is permissive, subject to reviewing the complete upstream repository, dependencies, and deployment obligations before distribution.
- Its model size and inference requirements make it unsuitable to add silently to the current lightweight API deployment.

## Integration boundary

- The adapter in `services/bge_m3_encoder.py` loads the model lazily.
- Install optional dependencies only from `requirements-embeddings.txt`.
- Do not add the optional dependency to the default requirements.
- Do not load model weights during normal API startup.
- Keep lexical retrieval as the production default until controlled evaluation is complete.

## Required experiments before any rollout

1. Build a human-reviewed query set with English, Arabic and Urdu examples.
2. Record relevant Quran/Hadith passage IDs and acceptable abstentions.
3. Compare lexical baseline, dense-only, and lexical+dense RRF on the same split.
4. Report Recall@K, MRR, nDCG@K, abstention precision/recall, latency, peak memory and model download size.
5. Inspect false positives manually, especially where similar wording points to different religious topics.
6. Have qualified reviewers verify source attribution and religious interpretation separately from retrieval ranking.

## Limitations

Language support claimed by a model card is not proof of equal retrieval quality for every language or for Islamic terminology. This project has not yet measured BGE-M3 on its own expert-reviewed benchmark. No accuracy improvement or scholarly correctness is claimed. The candidate must be re-evaluated if the benchmark, hardware, or licensing requirements change.
