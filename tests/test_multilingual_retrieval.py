"""Integration-level tests for supported Arabic/Urdu lexical retrieval terms.

These tests verify that selected normalized topic terms can retrieve matching
English corpus summaries. They do not establish broad multilingual understanding.
"""
import pytest

import rag_engine


@pytest.mark.parametrize(
    ("query", "candidate_text", "expected_topic"),
    [
        ("صبر", "The Quran teaches patience during hardship.", "Patience"),
        ("شكر", "Gratitude to Allah and thankfulness.", "Gratitude"),
        ("والدین", "Kindness and respect towards parents.", "Parents"),
        ("نماز", "Prayer and regular worship.", "Prayer"),
        ("روزہ", "Fasting during Ramadan.", "Fasting"),
        ("صدقہ", "Charity and giving to people in need.", "Charity"),
    ],
)
def test_supported_arabic_urdu_terms_retrieve_english_topic_summary(
    monkeypatch, query, candidate_text, expected_topic
):
    monkeypatch.setattr(
        rag_engine,
        "texts",
        [
            {
                "topic": expected_topic,
                "text": candidate_text,
                "reference": "fixture-source",
                "chunk_id": f"{expected_topic}:0",
            }
        ],
    )
    results = rag_engine.semantic_search(query)
    assert results
    assert results[0]["topic"] == expected_topic
    assert results[0]["reference"] == "fixture-source"


def test_unmapped_arabic_question_does_not_get_false_positive(monkeypatch):
    monkeypatch.setattr(
        rag_engine,
        "texts",
        [
            {
                "topic": "Patience",
                "text": "The Quran teaches patience.",
                "reference": "fixture-source",
                "chunk_id": "Patience:0",
            }
        ],
    )
    assert rag_engine.semantic_search("ما معنى ميكانيكا الكم؟") == []
