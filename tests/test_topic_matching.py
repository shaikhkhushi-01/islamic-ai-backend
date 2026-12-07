from services.search_service import find_best_match


def test_tawakkul_alias_matches_trust_topic():
    assert find_best_match(
        "Explain the Islamic concept of Tawakkul (reliance on Allah)",
        ["islam", "trust", "parents"],
    ) == "trust"


def test_islam_topic_does_not_match_islamic_substring():
    assert find_best_match(
        "Explain the Islamic concept of Tawakkul",
        ["islam", "parents"],
    ) is None


def test_unrelated_query_does_not_force_a_topic_match():
    assert find_best_match(
        "Explain quantum mechanics and black holes",
        ["islam", "prayer", "parents"],
    ) is None
