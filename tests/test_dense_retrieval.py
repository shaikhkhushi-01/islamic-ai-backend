import pytest

from services.dense_retrieval import DenseRetriever


class TinyEncoder:
    def encode(self, texts):
        mapping = {
            "patience during hardship": [1, 0],
            "kindness to parents": [0, 1],
            "patience": [0.9, 0.1],
            "parents": [0.1, 0.9],
            "opposite": [-1, 0],
        }
        return [mapping[text] for text in texts]


def test_dense_retriever_ranks_by_cosine_similarity_and_returns_metadata():
    retriever = DenseRetriever(
        TinyEncoder(),
        [
            {"chunk_id": "P", "text": "patience during hardship", "reference": "Q2:153"},
            {"chunk_id": "R", "text": "kindness to parents", "reference": "Q17:23"},
        ],
    )
    result = retriever.search("patience", limit=2)
    assert [item["chunk_id"] for item in result] == ["P", "R"]
    assert result[0]["reference"] == "Q2:153"
    assert result[0]["dense_score"] > result[1]["dense_score"]


def test_dense_retriever_supports_threshold_and_empty_documents():
    retriever = DenseRetriever(TinyEncoder(), [{"chunk_id": "P", "text": "patience during hardship"}])
    assert retriever.search("opposite", min_score=0.0) == []
    assert DenseRetriever(TinyEncoder(), []).search("patience") == []


@pytest.mark.parametrize(
    "documents",
    [
        [{"text": "patience during hardship"}, {"text": "kindness to parents"}],
    ],
)
def test_dense_retriever_rejects_inconsistent_or_invalid_vectors(documents):
    class BadEncoder:
        def encode(self, texts):
            return [[1, 0], [1, 0, 1]][:len(texts)]

    with pytest.raises(ValueError, match="same dimension"):
        DenseRetriever(BadEncoder(), documents).build_index()


def test_dense_retriever_rejects_zero_vector():
    class ZeroEncoder:
        def encode(self, texts):
            return [[0, 0] for _ in texts]

    with pytest.raises(ValueError, match="Zero-length"):
        DenseRetriever(ZeroEncoder(), [{"text": "patience"}]).build_index()


def test_dense_retriever_rejects_dimension_mismatch_for_query():
    class MismatchEncoder:
        def encode(self, texts):
            return [[1, 0] if text != "query" else [1, 0, 0] for text in texts]

    retriever = DenseRetriever(MismatchEncoder(), [{"text": "document"}])
    with pytest.raises(ValueError, match="dimensions differ"):
        retriever.search("query")
