from typing import Dict, List


def normalize_text(text: str) -> str:
    return " ".join(text.strip().split())


def to_table(labels: List[str], scores: List[float]) -> List[Dict[str, float]]:
    return [{"label": l, "confidence": s} for l, s in zip(labels, scores)]
