import os
import json
import tempfile
import unittest
import pandas as pd

from batch_triage import triage_file, triage_records


class TestJsonOutput(unittest.TestCase):
    def setUp(self):
        os.environ["BUG_AI_MOCK"] = "1"

    def test_jsonl_output_and_structure(self):
        df = pd.DataFrame([
            {"id": 1, "title": "Crash on upload", "description": "App crashes leading to data loss"},
        ])
        with tempfile.TemporaryDirectory() as td:
            input_csv = os.path.join(td, "in.csv")
            output_jsonl = os.path.join(td, "out.jsonl")
            df.to_csv(input_csv, index=False)
            triage_file(input_csv, output_jsonl, fmt="json", topk=2, threshold=0.6)
            with open(output_jsonl, "r", encoding="utf-8") as f:
                lines = [json.loads(line) for line in f]
            self.assertEqual(len(lines), 1)
            rec = lines[0]
            self.assertIn("topk_label_scores", rec)
            self.assertIsInstance(rec["topk_label_scores"], list)
            self.assertGreaterEqual(len(rec["topk_label_scores"]), 1)

    def test_custom_labels_override(self):
        df = pd.DataFrame([
            {"id": 2, "title": "Token leak", "description": "Potential token leak on login"},
        ])
        records = triage_records(df, labels=["Security", "UI/UX"], topk=2)
        self.assertEqual(len(records), 1)
        # Ensure labels processed and present in formatted strings
        self.assertIn("topk_labels", records[0])
        self.assertTrue(any("Security" in s for s in [records[0]["topk_labels"], records[0]["labels_above_threshold"]]))


if __name__ == "__main__":
    unittest.main()
