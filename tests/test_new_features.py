"""Tests for new features: severity, sentiment, similarity, assignment."""
import os
import unittest
from src.severity import estimate_severity
from src.sentiment import SentimentAnalyzer
from src.similarity import SimilarityDetector
from src.assignment import suggest_assignment


class TestNewFeatures(unittest.TestCase):
    def setUp(self):
        os.environ["BUG_AI_MOCK"] = "1"

    def test_severity_critical(self):
        text = "Production system down causing complete data loss for all users"
        severity = estimate_severity(text)
        self.assertEqual(severity, "Critical")

    def test_severity_major(self):
        text = "App crashes when clicking the submit button"
        severity = estimate_severity(text)
        self.assertEqual(severity, "Major")

    def test_severity_minor(self):
        text = "Minor typo in button label needs cosmetic fix"
        severity = estimate_severity(text)
        self.assertEqual(severity, "Minor")

    def test_sentiment_urgent(self):
        analyzer = SentimentAnalyzer(mock=True)
        text = "URGENT! The system is broken and not working at all!"
        result = analyzer.analyze(text)
        self.assertTrue(result['is_urgent'])

    def test_sentiment_frustrated(self):
        analyzer = SentimentAnalyzer(mock=True)
        text = "This is ridiculous and unacceptable, wasting my time"
        result = analyzer.analyze(text)
        self.assertTrue(result['is_frustrated'])

    def test_similarity_basic(self):
        detector = SimilarityDetector(mock=True)
        text1 = "App crashes when uploading large files"
        text2 = "Application crashes during file upload process"
        similarity = detector.compute_similarity(text1, text2)
        # Mock similarity is based on word overlap, so threshold should be lower
        self.assertGreater(similarity, 0.05)

    def test_similarity_find_similar(self):
        detector = SimilarityDetector(mock=True)
        query = "Database connection timeout"
        corpus = [
            "Database connection fails with timeout error",
            "UI button misaligned on mobile",
            "Performance issue with database queries"
        ]
        results = detector.find_similar(query, corpus, top_k=2, threshold=0.3)
        self.assertGreater(len(results), 0)
        self.assertIn("Database", results[0]['text'])

    def test_assignment_security(self):
        assignment = suggest_assignment(
            ["Security", "Backend"],
            [0.9, 0.7],
            priority="High",
            severity="Critical"
        )
        self.assertEqual(assignment['primary_team'], "Security Team")
        self.assertIn("Team Lead", assignment['escalate_to'])

    def test_assignment_ui(self):
        assignment = suggest_assignment(
            ["UI/UX"],
            [0.8],
            priority="Low",
            severity="Minor"
        )
        self.assertEqual(assignment['primary_team'], "Frontend Team")


if __name__ == "__main__":
    unittest.main()
