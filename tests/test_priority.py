import unittest

from src.categories import infer_priority


class TestPriorityHeuristics(unittest.TestCase):
    def test_security_keywords_high(self):
        text = "Potential SQL injection on login endpoint causing token leak."
        self.assertEqual(infer_priority(text, ["Security"], [0.9]), "High")

    def test_crash_keywords_high(self):
        text = "App crash when clicking save leading to data loss."
        self.assertEqual(infer_priority(text, ["UI/UX"], [0.4]), "High")

    def test_perf_medium(self):
        text = "Checkout flow is slow and times out under load."
        self.assertEqual(infer_priority(text, ["Performance"], [0.7]), "Medium")

    def test_ui_low(self):
        text = "Minor typo and spacing on settings page."
        self.assertEqual(infer_priority(text, ["UI/UX"], [0.6]), "Low")

    def test_fallback_medium(self):
        text = "Database migration causes occasional deadlocks."
        self.assertEqual(infer_priority(text, ["Backend"], [0.65]), "Medium")


if __name__ == "__main__":
    unittest.main()
