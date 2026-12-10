import unittest

from services.confidence_service import calculate_confidence
from services.prompt_service import build_prompt


class CitationIntegrityTests(unittest.TestCase):
    def test_prompt_forbids_quoting_paraphrases(self):
        prompt = build_prompt(
            "Explain Qur'an 29:45",
            "Qur'an 29:45: Editorial summary. Wording: paraphrase. "
            "Translator not recorded. Reference: Qur'an 29:45",
        )
        self.assertIn("Never put paraphrases", prompt)
        self.assertIn("unknown translator attribution", prompt)
        self.assertIn("Never invent or reconstruct", prompt)

    def test_prompt_forbids_unretrieved_hadith_citations(self):
        prompt = build_prompt("Importance of prayer", "Qur'an 4:103 summary")
        self.assertIn("Cite only references explicitly present", prompt)
        self.assertIn("Keep Qur'an and Hadith references distinct", prompt)

    def test_confidence_is_not_reported_as_probability(self):
        self.assertNotIn("%", calculate_confidence("some retrieved context"))
        self.assertIn("not independently verified", calculate_confidence("some retrieved context"))
        self.assertIn("Insufficient", calculate_confidence(""))


if __name__ == "__main__":
    unittest.main()
