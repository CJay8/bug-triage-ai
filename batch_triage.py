import os
import json
from typing import List, Optional
import pandas as pd
from pathlib import Path

from src.classifier import ZeroShotClassifier
from src.categories import DEFAULT_LABELS, infer_priority
from src.severity import estimate_severity
from src.sentiment import SentimentAnalyzer
from src.assignment import suggest_assignment, format_assignment
from src.logging_config import setup_logging, get_logger

# Setup logging
logger = setup_logging(log_level=os.environ.get("LOG_LEVEL", "INFO"))


def triage_dataframe(df: pd.DataFrame, topk: int = 3, threshold: float = 0.5, labels: Optional[List[str]] = None, hypothesis_template: str = "This issue is related to {}.", enable_advanced: bool = True) -> pd.DataFrame:
    """Triage a dataframe of bugs with optional advanced features."""
    logger.info(f"Starting batch triage for {len(df)} bugs")
    
    clf = ZeroShotClassifier()
    sentiment_analyzer = SentimentAnalyzer() if enable_advanced else None
    
    rows = []
    for idx, row in df.iterrows():
        desc = str(row.get("description", ""))
        
        try:
            # Classification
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
            
            # Priority and Severity
            priority = infer_priority(desc, labels_out, scores)
            severity = estimate_severity(desc, top_label, top_score, priority)
            
            # Sentiment analysis
            sentiment_data = {}
            if sentiment_analyzer:
                try:
                    sentiment_result = sentiment_analyzer.analyze(desc)
                    sentiment_data = {
                        "sentiment": sentiment_result.get("sentiment", "NEUTRAL"),
                        "is_urgent": sentiment_result.get("is_urgent", False),
                        "is_frustrated": sentiment_result.get("is_frustrated", False),
                    }
                except Exception as e:
                    logger.warning(f"Sentiment analysis failed for row {idx}: {e}")
                    sentiment_data = {"sentiment": "UNKNOWN", "is_urgent": False, "is_frustrated": False}
            
            # Assignment suggestion
            assignment = suggest_assignment(labels_out, scores, priority, severity)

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
                "severity": severity,
                "assigned_team": assignment.get("primary_team", "Unassigned"),
                "escalate_to": ", ".join(assignment.get("escalate_to", [])),
                "sentiment": sentiment_data.get("sentiment", ""),
                "is_urgent": sentiment_data.get("is_urgent", False),
                "is_frustrated": sentiment_data.get("is_frustrated", False),
                "topk_labels": topk_str,
                "labels_above_threshold": above_thresh_str,
                "threshold": threshold,
            })
            
        except Exception as e:
            logger.error(f"Error processing row {idx}: {e}")
            rows.append({
                "id": row.get("id"),
                "title": row.get("title"),
                "description": desc,
                "top_label": "ERROR",
                "top_confidence": 0.0,
                "priority": "Unknown",
                "severity": "Unknown",
                "assigned_team": "Unassigned",
                "escalate_to": "",
                "sentiment": "ERROR",
                "is_urgent": False,
                "is_frustrated": False,
                "topk_labels": "",
                "labels_above_threshold": "",
                "threshold": threshold,
            })
    
    logger.info(f"Completed batch triage for {len(rows)} bugs")
    return pd.DataFrame(rows)


def triage_records(df: pd.DataFrame, topk: int = 3, threshold: float = 0.5, labels: Optional[List[str]] = None, hypothesis_template: str = "This issue is related to {}.", enable_advanced: bool = True) -> list[dict]:
    res_df = triage_dataframe(df, topk=topk, threshold=threshold, labels=labels, hypothesis_template=hypothesis_template, enable_advanced=enable_advanced)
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


def triage_file(input_path: str, output_path: str, topk: int = 3, threshold: float = 0.5, labels: Optional[List[str]] = None, fmt: str = "csv", hypothesis_template: str = "This issue is related to {}.", enable_advanced: bool = True) -> None:
    """Triage bugs from CSV file and save results."""
    logger.info(f"Reading input from: {input_path}")
    
    try:
        df = pd.read_csv(input_path)
        logger.info(f"Loaded {len(df)} rows from CSV")
    except Exception as e:
        logger.error(f"Failed to read input file: {e}")
        raise
    
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    if fmt == "json":
        records = triage_records(df, topk=topk, threshold=threshold, labels=labels, hypothesis_template=hypothesis_template, enable_advanced=enable_advanced)
        with open(output_path, "w", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        logger.info(f"Wrote triaged JSONL to: {output_path}")
        print(f"✅ Wrote triaged JSONL to: {output_path}")
    else:
        result = triage_dataframe(df, topk=topk, threshold=threshold, labels=labels, hypothesis_template=hypothesis_template, enable_advanced=enable_advanced)
        result.to_csv(output_path, index=False)
        logger.info(f"Wrote triaged CSV to: {output_path}")
        print(f"✅ Wrote triaged results to: {output_path}")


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
