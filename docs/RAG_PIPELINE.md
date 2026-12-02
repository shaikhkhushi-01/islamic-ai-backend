# RAG Pipeline

## Implemented retrieval
The current implementation is lightweight lexical/fuzzy retrieval. It does not use transformer embeddings, FAISS, a vector database, or a learned dense retriever.

## Index construction
1. build_index() reads topic, detailed_content, and content from the SQLite knowledge table.
2. It prefers detailed_content when present; otherwise it uses content.
3. Text is split into sequential chunks of at most 700 characters.
4. Each chunk retains its topic label in memory.

The variable named index is currently None; no vector index is built.

## Query scoring
Text normalization lowercases text, replaces punctuation with spaces, and collapses whitespace. Query and candidate token sets are compared.

The score combines:
- Token overlap: intersection size divided by the number of unique query tokens, multiplied by 100.
- RapidFuzz token_set_ratio between original query and candidate text.

Final score = 0.65 * overlap_score + 0.35 * fuzzy_score. Positive candidates are sorted descending and the top three are returned.

## Orchestration
The chat service first calls a separate retrieval service. If it returns no context, the service falls back to a database search and then semantic_search() in this module. Despite that function name, this module performs lexical/fuzzy matching, not embedding-based semantic retrieval.

If context passes the sufficiency check, the prompt builder supplies it to the Groq model. The response is then passed through heuristic validation.

## Limitations
- Token overlap is sensitive to vocabulary mismatch and paraphrases.
- No stemming, language-aware tokenization, or dense embeddings are used here.
- Chunks are split by character count, not semantic boundaries.
- Top-three cutoff and score weights have not been validated against a labelled dataset in this repository.
- Retrieval scores are not calibrated relevance probabilities.
- Quran and Hadith search modules need independent evaluation.

## Reproducibility
Changes to chunk size or scoring weights should include a retrieval evaluation dataset, recorded configuration, and before/after metrics.
