import unittest

from services.query_service import normalize_query_tokens, rewrite_query
from services.confidence_service import calculate_confidence


class QueryServiceTests(unittest.TestCase):
    def test_salah_expands_to_prayer(self):
        self.assertIn("prayer", normalize_query_tokens("What is Salah?"))
        self.assertIn("prayer", rewrite_query("What is Salah?").lower())

    def test_roza_expands_to_fasting(self):
        tokens = normalize_query_tokens("Roza kyun rakha jata hai?")
        self.assertIn("fasting", tokens)
        self.assertIn("sawm", tokens)

    def test_forgiveness_phrase_expands_to_tawbah(self):
        tokens = normalize_query_tokens("Allah se maafi kaise maange?")
        self.assertTrue({"forgiveness", "repentance", "tawbah"}.issubset(tokens))

    def test_charity_expands_to_sadaqah_and_zakat(self):
        tokens = normalize_query_tokens("Islam mein charity ka kya importance hai?")
        self.assertIn("charity", tokens)
        self.assertIn("sadaqah", tokens)
        self.assertIn("zakat", tokens)

    def test_confidence_never_claims_one_hundred_percent(self):
        context = "Quran reference " + ("relevant evidence " * 100)
        self.assertNotEqual(calculate_confidence(context), "100%")


if __name__ == "__main__":
    unittest.main()
