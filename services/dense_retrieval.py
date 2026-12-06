"""Optional dense retrieval adapter with an injected embedding encoder.

The module intentionally does not download or select a model. Supply an encoder
whose encode(texts) method returns one vector per input text. This keeps model
choice, licensing, deployment size and benchmark approval separate.
"""
import math


def _unit_vector(vector):
    values = [float(value) for value in vector]
    if not values:
        raise ValueError("Embedding vectors must not be empty")
    if any(not math.isfinite(value) for value in values):
        raise ValueError("Embedding vectors must contain only finite values")
    norm = math.sqrt(sum(value * value for value in values))
    if norm == 0:
        raise ValueError("Zero-length embedding vectors are not searchable")
    return [value / norm for value in values]


class DenseRetriever:
    def __init__(self, encoder, documents):
        if not hasattr(encoder, "encode"):
            raise TypeError("encoder must provide encode(texts)")
        self.encoder = encoder
        self.documents = [dict(document) for document in documents]
        self._vectors = None

    def build_index(self):
        texts = [str(item.get("text") or "") for item in self.documents]
        if not texts:
            self._vectors = []
            return self
        vectors = self.encoder.encode(texts)
        if len(vectors) != len(texts):
            raise ValueError("Encoder must return one vector per document")
        normalized = [_unit_vector(vector) for vector in vectors]
        dimensions = {len(vector) for vector in normalized}
        if len(dimensions) != 1:
            raise ValueError("All document embeddings must have the same dimension")
        self._vectors = normalized
        return self

    def search(self, query, *, limit=5, min_score=-1.0):
        if limit <= 0:
            raise ValueError("limit must be positive")
        if not -1.0 <= min_score <= 1.0:
            raise ValueError("min_score must be between -1 and 1")
        if self._vectors is None:
            self.build_index()
        if not self.documents:
            return []

        query_vectors = self.encoder.encode([query])
        if len(query_vectors) != 1:
            raise ValueError("Encoder must return exactly one query embedding")
        query_vector = _unit_vector(query_vectors[0])
        if len(query_vector) != len(self._vectors[0]):
            raise ValueError("Query and document embedding dimensions differ")

        ranked = []
        for document, vector in zip(self.documents, self._vectors):
            score = sum(left * right for left, right in zip(query_vector, vector))
            if score >= min_score:
                result = dict(document)
                result["dense_score"] = score
                ranked.append(result)
        ranked.sort(
            key=lambda item: (
                -item["dense_score"],
                item.get("chunk_id") or item.get("reference") or "",
            )
        )
        return ranked[:limit]
