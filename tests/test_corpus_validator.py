import unittest

from scripts.validate_corpus import validate_records


class CorpusValidatorTests(unittest.TestCase):
    def test_valid_starter_records_pass_structural_checks(self):
        quran = [{
            "surah": "Al-Fatiha", "surah_number": 1, "ayah": 1,
            "topic": "guidance", "text": "Meaning", "reference": "Qur'an 1:1",
            "source_url": "https://quran.com/1/1",
            "text_type": "paraphrase",
            "translation_attribution": "Editorial summary; not a verbatim translation",
        }]
        hadith = [{
            "topic": "prayer", "book": "Sahih al-Bukhari", "number": "527",
            "text": "Summary", "reference": "Sahih al-Bukhari 527",
            "source_url": "https://sunnah.com/bukhari:527",
            "text_type": "paraphrase", "wording_status": "Summary, not a quotation",
        }]
        report = validate_records(quran, hadith)
        self.assertEqual(report["errors"], [])

    def test_invalid_quran_ayah_and_mismatched_reference_are_errors(self):
        quran = [{
            "surah": "Al-Fatiha", "surah_number": 1, "ayah": 8,
            "topic": "guidance", "text": "Meaning", "reference": "Qur'an 1:7",
            "source_url": "https://quran.com/1/7",
            "text_type": "paraphrase", "translation_attribution": "Editorial summary",
        }]
        report = validate_records(quran, [])
        self.assertTrue(any("outside the valid range" in item for item in report["errors"]))

    def test_duplicate_quran_locators_are_errors(self):
        row = {
            "surah": "Al-Fatiha", "surah_number": 1, "ayah": 1,
            "topic": "guidance", "text": "Meaning", "reference": "Qur'an 1:1",
            "source_url": "https://quran.com/1/1",
            "text_type": "paraphrase", "translation_attribution": "Editorial summary",
        }
        report = validate_records([row, dict(row)], [])
        self.assertTrue(any("duplicate Quran locator" in item for item in report["errors"]))

    def test_missing_hadith_grade_is_warning_not_invented_failure(self):
        hadith = [{
            "topic": "prayer", "book": "Sahih al-Bukhari", "number": "527",
            "text": "Summary", "reference": "Sahih al-Bukhari 527",
            "source_url": "https://sunnah.com/bukhari:527",
            "text_type": "paraphrase", "wording_status": "Summary, not a quotation",
        }]
        report = validate_records([], hadith)
        self.assertEqual(report["errors"], [])
        self.assertTrue(any("grading and grading authority" in item for item in report["warnings"]))

    def test_insecure_source_url_is_error(self):
        quran = [{
            "surah": "Al-Fatiha", "surah_number": 1, "ayah": 1,
            "topic": "guidance", "text": "Meaning", "reference": "Qur'an 1:1",
            "source_url": "http://quran.com/1/1",
            "text_type": "paraphrase", "translation_attribution": "Editorial summary",
        }]
        report = validate_records(quran, [])
        self.assertTrue(any("HTTPS" in item for item in report["errors"]))


if __name__ == "__main__":
    unittest.main()
