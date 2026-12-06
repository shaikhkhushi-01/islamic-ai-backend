from services.bge_m3_encoder import BgeM3Encoder


class FakeModel:
    def __init__(self):
        self.calls = []

    def encode(self, texts, **kwargs):
        self.calls.append((texts, kwargs))
        return [[1.0, 0.0] for _ in texts]


def test_bge_m3_encoder_wraps_model_and_normalizes_embeddings():
    model = FakeModel()
    encoder = BgeM3Encoder(model=model)
    assert encoder.encode(["sabr", "صبر"]) == [[1.0, 0.0], [1.0, 0.0]]
    texts, options = model.calls[0]
    assert texts == ["sabr", "صبر"]
    assert options["normalize_embeddings"] is True
    assert options["convert_to_numpy"] is True


def test_bge_m3_encoder_empty_input_does_not_call_model():
    model = FakeModel()
    assert BgeM3Encoder(model=model).encode([]) == []
    assert model.calls == []


def test_bge_m3_encoder_rejects_invalid_inputs():
    encoder = BgeM3Encoder(model=FakeModel())
    try:
        encoder.encode("not a list")
    except TypeError as exc:
        assert "list or tuple" in str(exc)
    else:
        raise AssertionError("expected TypeError")
