from quran_engine import search_quran


def test_parent_kindness_question_finds_quran_17_23():
    results = search_quran(
        "What does the Quran teach about being kind to parents? Mention Quran 17:23."
    )

    assert results
    assert any(item.get("reference") == "Qur'an 17:23" for item in results)


def test_general_kindness_question_finds_quran_evidence():
    results = search_quran("What are the main teachings of Islam about kindness?")

    assert results
    assert any("kindness" in item.get("text", "").lower() for item in results)
