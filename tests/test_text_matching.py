import os
import unittest

# The unit tests use only local matching helpers; these dummy values prevent
# config.py from requiring production secrets during import.
os.environ.setdefault('SECRET_KEY', 'unit-test-secret')
os.environ.setdefault('GROQ_API_KEY', 'unit-test-key')

from services.text_matching import tokens, topic_score, text_score
from ai_engine import detect_emotion


class TextMatchingTests(unittest.TestCase):
    def test_islamic_aliases_normalize_to_same_topic(self):
        self.assertEqual(tokens("What is Salah?"), tokens("What is prayer?"))
        self.assertEqual(tokens("roza"), tokens("fasting"))
        self.assertEqual(tokens("sadaqah"), tokens("charity"))

    def test_unrelated_topics_do_not_match(self):
        self.assertEqual(topic_score("What is fasting in Islam?", "hijab"), 0)
        self.assertEqual(topic_score("How can Allah forgive our sins?", "prayer"), 0)

    def test_question_matches_its_topic(self):
        self.assertGreaterEqual(topic_score("What is Salah?", "prayer"), 60)
        self.assertGreaterEqual(topic_score("Importance of charity", "charity"), 60)
        self.assertGreaterEqual(topic_score("What is fasting in Islam?", "fasting"), 60)

    def test_sadaqah_is_not_misclassified_as_sad(self):
        self.assertIsNone(detect_emotion("What is sadaqah?"))
        self.assertEqual(detect_emotion("I feel sad"), "sad")

    def test_unrelated_context_has_no_query_overlap(self):
        self.assertEqual(text_score("fasting", "Hijab is modest dress in Islam."), 0)\n        # One incidental shared word in a two-term query must not pass a 60% threshold.\n        self.assertLess(text_score("fasting Islam", "Hijab is modest dress in Islam."), 60)


if __name__ == "__main__":
    unittest.main()
