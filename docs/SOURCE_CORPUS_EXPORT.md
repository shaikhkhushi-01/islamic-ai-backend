# Exporting curated scripture records for dense experiments

Create the exact JSONL document format consumed by the BGE-M3 runtime runner:

```bash
python -m scripts.export_source_corpus --quran data/quran.json --hadith data/hadith.json --output evaluation/source_documents.jsonl
```

The exporter:
- creates stable IDs from Quran surah/ayah and Hadith collection/number;
- preserves source URLs, references, topic and wording/translation attribution;
- rejects duplicate IDs and empty text;
- does not rewrite, translate, authenticate or expand any source record.

The output is a retrieval input, **not** a gold benchmark. Source relevance labels still require independent qualified review. The curated corpus is small and incomplete; report corpus size and limitations in every experiment.
