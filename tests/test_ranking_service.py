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


def test_natural_language_prayer_question_matches_prayer_record():
    record = {
        "topic": "prayer",
        "content": "Muslims establish five daily prayers.",
        "detailed": "Prayer is prescribed at appointed times for remembrance of Allah.",
        "reference": "Qur'an 4:103",
    }
    ranked = rank_results("Why do Muslims pray five times a day?", [record])
    assert ranked and ranked[0]["topic"] == "prayer"


def test_ramadan_purpose_question_matches_fasting_record():
    record = {
        "topic": "fasting",
        "content": "Fasting in Ramadan develops taqwa.",
        "detailed": "Fasting is prescribed so believers may become mindful of Allah (Qur'an 2:183).",
        "reference": "Qur'an 2:183",
    }
    ranked = rank_results("What is the purpose of fasting in Ramadan?", [record])
    assert ranked and ranked[0]["topic"] == "fasting"
