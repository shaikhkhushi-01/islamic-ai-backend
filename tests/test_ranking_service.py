from services.ranking_service import rank_results


def test_rank_uses_detailed_evidence_not_only_short_topic():
    records = [
        {
            "topic": "worship",
            "content": "Worship Allah sincerely.",
            "detailed": (
                "Muslims fast during Ramadan to develop God-consciousness "
                "and self-restraint. Qur'an 2:183."
            ),
            "reference": "Qur'an 2:183",
        },
        {
            "topic": "charity",
            "content": "Charity helps people in need.",
            "detailed": "",
            "reference": "",
        },
    ]

    ranked = rank_results("What is the purpose of fasting during Ramadan?", records)

    assert ranked
    assert ranked[0]["topic"] == "worship"


def test_unrelated_query_does_not_match_generic_records():
    records = [
        {
            "topic": "charity",
            "content": "Charity helps people in need.",
            "detailed": "",
            "reference": "",
        }
    ]

    assert rank_results("How are planets formed in space?", records) == []
