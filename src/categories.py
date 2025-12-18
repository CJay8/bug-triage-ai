from typing import List
import re

DEFAULT_LABELS: List[str] = [
    "UI/UX",
    "Backend",
    "Performance",
    "Security",
    "Database",
    "API",
    "DevOps",
    "Accessibility",
    "Documentation",
    "Testing",
]

_SECURITY_KEYWORDS = [
    r"\b(xss|cross[- ]site\s+scripting)\b",
    r"\b(sql\s*injection)\b",
    r"\b(auth|authentication|authorization|privilege\s*escalation)\b",
    r"\b(ssrf|csrf)\b",
    r"\b(encrypt|encryption|plaintext|token\s*leak|secret)\b",
]

_CRASH_KEYWORDS = [
    r"\b(crash|segfault|exception|fatal|panic)\b",
    r"\b(data\s*loss|corruption|lost\s*data)\b",
]

_OUTAGE_KEYWORDS = [
    r"\b(outage|downtime|unavailable|service\s*down|incident)\b",
]

_PERF_KEYWORDS = [
    r"\b(slow|latency|timeout|time\s*out|hang|lag)\b",
]

_UI_LOW_KEYWORDS = [
    r"\b(typo|misspell|alignment|color|spacing|cosmetic)\b",
]

_PRIORITY_ORDER = ["High", "Medium", "Low"]


def _matches_any(text: str, patterns: List[str]) -> bool:
    txt = text.lower()
    for pat in patterns:
        if re.search(pat, txt):
            return True
    return False


def infer_priority(text: str, top_labels: List[str], top_scores: List[float]) -> str:
    """
    Simple heuristic to infer priority from text and predicted labels.

    Rules (first match wins):
    - High: security keywords, crashes/data-loss, production outages
    - Medium: performance degradation or top label 'Performance'/'Backend' with high confidence
    - Low: minor UI keywords or top label 'UI/UX' with moderate confidence
    """
    if _matches_any(text, _SECURITY_KEYWORDS) or _matches_any(text, _CRASH_KEYWORDS) or _matches_any(text, _OUTAGE_KEYWORDS):
        return "High"

    # Consider performance or backend with stronger confidence
    if (top_labels and top_labels[0] in {"Performance", "Backend"}) and (top_scores and top_scores[0] >= 0.6):
        return "Medium"

    if _matches_any(text, _PERF_KEYWORDS):
        return "Medium"

    if _matches_any(text, _UI_LOW_KEYWORDS):
        return "Low"

    # Fallback based on top label
    if top_labels:
        if top_labels[0] == "Security":
            return "High"
        if top_labels[0] in {"Performance", "Backend", "Database", "API", "DevOps"}:
            return "Medium"

    return "Low"
