import unittest

from app.ai.community_analyzer import CommunityPostAnalyzer


class CommunityAnalyzerLanguageTests(unittest.TestCase):
    def test_arabic_french_and_derja_are_not_sent_to_english_model(self):
        analyzer = CommunityPostAnalyzer()
        for text in (
            "\u0645\u0627 \u0644\u0642\u064a\u062a\u0634 \u0627\u0644\u062f\u0648\u0627\u0621",
            "Je ne trouve pas ce médicament en pharmacie",
            "ma3andich l'insuline",
            "Metformine mahich mawjouda fi Sousse, lawwejt fi barcha pharmacies.",
        ):
            with self.subTest(text=text):
                result = analyzer.analyze(text)
                self.assertEqual(result["status"], "unsupported_language")
                self.assertIsNone(result["label"])
                self.assertIsNone(result["confidence"])

    def test_ambiguous_short_text_requires_review_without_prediction(self):
        result = CommunityPostAnalyzer().analyze("Levothyrox Sfax")
        self.assertEqual(result["status"], "requires_review")
        self.assertIsNone(result["label"])
        self.assertIsNone(result["confidence"])


if __name__ == "__main__":
    unittest.main()
