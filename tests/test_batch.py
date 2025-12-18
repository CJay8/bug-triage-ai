import os
import unittest
import pandas as pd

from batch_triage import triage_dataframe


class TestBatchTriage(unittest.TestCase):
    def setUp(self):
        os.environ["BUG_AI_MOCK"] = "1"

    def test_triage_dataframe_outputs(self):
        df = pd.DataFrame([
            {"id": 1, "title": "Crash on upload", "description": "App crashes leading to data loss"},
            {"id": 2, "title": "Checkout slow", "description": "Checkout flow is slow with timeouts"},
        ])
        res = triage_dataframe(df, topk=3, threshold=0.6)
        self.assertEqual(len(res), 2)
        self.assertIn("top_label", res.columns)
        self.assertIn("priority", res.columns)
        self.assertIn("topk_labels", res.columns)
        self.assertIn("labels_above_threshold", res.columns)
        self.assertIn("threshold", res.columns)
        # Expect high priority for crash, medium for performance
        self.assertEqual(res.iloc[0]["priority"], "High")
        self.assertIn(res.iloc[1]["priority"], {"Medium", "High"})


if __name__ == "__main__":
    unittest.main()
