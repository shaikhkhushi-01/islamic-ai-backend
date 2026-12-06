"""Optional BGE-M3 encoder adapter.

Install the optional dependencies from requirements-embeddings.txt before use.
The model is loaded only when this adapter is instantiated; importing the API
does not download model weights or change the production retrieval path.
"""
class BgeM3Encoder:
    def __init__(self, model_name="BAAI/bge-m3", *, device=None, model=None):
        if model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    "BGE-M3 support requires: pip install -r requirements-embeddings.txt"
                ) from exc
            options = {"device": device} if device else {}
            model = SentenceTransformer(model_name, **options)
        self.model = model

    def encode(self, texts):
        if not isinstance(texts, (list, tuple)):
            raise TypeError("texts must be a list or tuple of strings")
        if any(not isinstance(text, str) for text in texts):
            raise TypeError("every input must be a string")
        if not texts:
            return []
        vectors = self.model.encode(
            list(texts),
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return vectors.tolist() if hasattr(vectors, "tolist") else [list(row) for row in vectors]
