import os
import json
from typing import List, Optional
import pandas as pd
from pathlib import Path

from src.classifier import ZeroShotClassifier
from src.categories import DEFAULT_LABELS, infer_priority


def triage_dataframe(df: pd.DataFrame, topk: int = 3, threshold: float = 0.5, labels: Optional[List[str]] = None, hypothesis_template: str = "This issue is related to {}.") -> pd.DataFrame:
    clf = ZeroShotClassifier()
    rows = []
    for _, row in df.iterrows():
        desc = str(row.get("description", ""))
        res = clf.classify(
            desc,
            candidate_labels=labels or DEFAULT_LABELS,
            hypothesis_template=hypothesis_template,
            multi_label=True,
        )
        labels_out = res.get("labels", [])
        scores = res.get("scores", [])
        top_label = labels_out[0] if labels_out else None
        top_score = scores[0] if scores else None
        priority = infer_priority(desc, labels_out, scores)

        # Build formatted outputs
        def fmt_pairs(ls, ss, k=None):
            pairs = list(zip(ls, ss))
            if k is not None:
                pairs = pairs[:k]
            return ", ".join([f"{l} ({s:.2f})" for l, s in pairs])

        topk_str = fmt_pairs(labels_out, scores, k=topk)
        above_thresh = [(l, s) for l, s in zip(labels_out, scores) if s >= threshold]
        above_thresh_str = ", ".join([f"{l} ({s:.2f})" for l, s in above_thresh])

        rows.append({
            "id": row.get("id"),
            "title": row.get("title"),
            "description": desc,
            "top_label": top_label,
            "top_confidence": top_score,
            "priority": priority,
            "topk_labels": topk_str,
            "labels_above_threshold": above_thresh_str,
            "threshold": threshold,
        })
    return pd.DataFrame(rows)


def triage_records(df: pd.DataFrame, topk: int = 3, threshold: float = 0.5, labels: Optional[List[str]] = None, hypothesis_template: str = "This issue is related to {}.") -> list[dict]:
    res_df = triage_dataframe(df, topk=topk, threshold=threshold, labels=labels, hypothesis_template=hypothesis_template)
    records: list[dict] = []
    for _, r in res_df.iterrows():
        rec = r.to_dict()
        # Parse formatted strings into structured pairs for JSON consumers
        def parse_pairs(s: str) -> list[dict]:
            pairs = []
            for part in [p.strip() for p in s.split(",") if p.strip()]:
                if "(" in part and part.endswith(")"):
                    label = part[: part.rfind("(")].strip()
                    try:
                        score = float(part[part.rfind("(") + 1 : -1])
                    except ValueError:
                        score = None
                    pairs.append({"label": label, "score": score})
                else:
                    pairs.append({"label": part, "score": None})
            return pairs
        rec["topk_label_scores"] = parse_pairs(rec.get("topk_labels", ""))
        rec["label_scores_above_threshold"] = parse_pairs(rec.get("labels_above_threshold", ""))
        records.append(rec)
    return records


def triage_file(input_path: str, output_path: str, topk: int = 3, threshold: float = 0.5, labels: Optional[List[str]] = None, fmt: str = "csv", hypothesis_template: str = "This issue is related to {}.") -> None:
    df = pd.read_csv(input_path)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        records = triage_records(df, topk=topk, threshold=threshold, labels=labels, hypothesis_template=hypothesis_template)
        with open(output_path, "w", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"Wrote triaged JSONL to: {output_path}")
    else:
        result = triage_dataframe(df, topk=topk, threshold=threshold, labels=labels, hypothesis_template=hypothesis_template)
        result.to_csv(output_path, index=False)
        print(f"Wrote triaged results to: {output_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Batch triage bug reports from CSV")
    parser.add_argument("input", help="Input CSV path (requires 'description' column)")
    parser.add_argument("output", nargs="?", default="data/triaged.csv", help="Output path (CSV or JSONL)")
    parser.add_argument("--mock", dest="mock", action="store_true", help="Use mock classifier (sets BUG_AI_MOCK=1)")
    parser.add_argument("--topk", type=int, default=3, help="Write top-k labels with scores (default: 3)")
    parser.add_argument("--threshold", type=float, default=0.5, help="Confidence threshold for filtering labels (default: 0.5)")
    parser.add_argument("--format", choices=["csv", "json"], default="csv", help="Output format: csv or json (JSONL)")
    parser.add_argument("--labels", type=str, default=None, help="Comma-separated custom labels to classify against")
    parser.add_argument("--labels-file", type=str, default=None, help="File containing one label per line")
    parser.add_argument("--hypothesis-template", type=str, default="This issue is related to {}.", help="Hypothesis template for zero-shot classification")
    args = parser.parse_args()

    if args.mock:
        os.environ["BUG_AI_MOCK"] = "1"
    # Resolve labels
    custom_labels = None
    if args.labels_file:
        with open(args.labels_file, "r", encoding="utf-8") as lf:
            custom_labels = [line.strip() for line in lf if line.strip()]
    elif args.labels:
        custom_labels = [l.strip() for l in args.labels.split(",") if l.strip()]

    triage_file(args.input, args.output, topk=args.topk, threshold=args.threshold, labels=custom_labels, fmt=args.format, hypothesis_template=args.hypothesis_template)
