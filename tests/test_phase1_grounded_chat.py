import unittest
from unittest.mock import patch

from services.chat_service import process_chat


class PhaseOneGroundedChatTests(unittest.TestCase):
    USER = {"id": 77}

    def _run_question(self, question, topic, reference, scripture=None):
        knowledge_context = (
            f"Topic: {topic}\n"
            f"Detailed evidence explaining the Islamic purpose and practice. "
            f"Source references: {reference}"
        )
        scripture = scripture or []
        with patch("services.chat_service.rewrite_query", side_effect=lambda value: value), \
             patch("services.chat_service.handle_greeting", return_value=None), \
             patch("services.chat_service.retrieve_context", return_value={
                 "context": knowledge_context,
                 "topic": topic,
                 "related": [],
                 "references": [
                     {"label": item.strip(), "type": "knowledge"}
                     for item in reference.split(";")
                 ],
                 "reference_text": reference,
             }), \
             patch("services.chat_service.search_quran", return_value=scripture), \
             patch("services.chat_service.search_hadith", return_value=[]), \
             patch("services.chat_service.ask_groq", return_value="A grounded explanatory answer."), \
             patch("services.chat_service._save_chat_history"), \
             patch("services.chat_service.validate_response", return_value=True), \
             patch("services.chat_service.calculate_confidence", return_value="Evidence retrieved"):
            result = process_chat(question, self.USER)

        self.assertEqual(result["reply"], "A grounded explanatory answer.")
        self.assertTrue(result["references"])
        labels = " ".join(item["label"] for item in result["references"])
        for expected in reference.split(";"):
            self.assertIn(expected.strip(), labels)
        return result

    def test_prayer_question_generates_answer_with_knowledge_references(self):
        self._run_question(
            "Why do Muslims pray five times a day?",
            "prayer",
            "Qur'an 4:103; Qur'an 20:14; Qur'an 29:45; Sahih al-Bukhari 349",
        )

    def test_fasting_question_generates_explanation_not_excerpt_only(self):
        verse = {
            "surah": "Al-Baqarah",
            "surah_number": 2,
            "ayah": 183,
            "text": "Fasting is prescribed so that believers may develop taqwa.",
            "reference": "Qur'an 2:183",
            "source_url": "https://quran.com/2/183",
            "text_type": "paraphrase",
            "translation_attribution": "Editorial summary, not a verbatim translation.",
        }
        result = self._run_question(
            "What is the purpose of fasting in Ramadan?",
            "fasting",
            "Qur'an 2:183; Qur'an 2:184–185; Sahih al-Bukhari 38",
            scripture=[verse],
        )
        self.assertTrue(any(item["type"] == "quran" for item in result["references"]))

    def test_charity_question_has_specific_quran_references(self):
        self._run_question(
            "Why is charity important in Islam?",
            "charity",
            "Qur'an 2:261; Qur'an 2:267; Qur'an 2:271; Qur'an 9:60; Qur'an 76:8",
        )


if __name__ == "__main__":
    unittest.main()
