from services.knowledge_refresh import CORE_KNOWLEDGE


def test_core_prayer_and_fasting_entries_have_detailed_citations():
    prayer = CORE_KNOWLEDGE["prayer"]
    fasting = CORE_KNOWLEDGE["fasting"]

    assert "Qur'an 4:103" in prayer["detailed"]
    assert "Qur'an 20:14" in prayer["detailed"]
    assert "Qur'an 2:183" in fasting["detailed"]
    assert "Sahih al-Bukhari 38" in fasting["detailed"]
    assert prayer["reference"]
    assert fasting["reference"]
