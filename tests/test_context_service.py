from services.context_service import has_enough_context


def test_accepts_short_seed_knowledge_sentence():
    assert has_enough_context("Fasting in Ramadan teaches patience and self-control.")


def test_accepts_prayer_evidence_context():
    context = (
        "The five daily salah are an obligation taught by Allah and His Messenger. "
        "Prayer is prescribed at appointed times (Qur'an 4:103)."
    )
    assert has_enough_context(context)


def test_rejects_empty_and_trivial_context():
    assert not has_enough_context("")
    assert not has_enough_context("Prayer")
    assert not has_enough_context("   ")
