"""Severity estimation module (Critical, Major, Minor)."""
import re
from typing import List


SEVERITY_LEVELS = ["Critical", "Major", "Minor"]


_CRITICAL_PATTERNS = [
    r"\b(data\s*loss|corruption|security\s*breach|breach)\b",
    r"\b(production\s*down|outage|system\s*down|total\s*failure)\b",
    r"\b(catastrophic|fatal|critical\s*bug|blocker)\b",
    r"\b(all\s*users|entire\s*system|complete\s*failure)\b",
]

_MAJOR_PATTERNS = [
    r"\b(crash|exception|error|hang|freeze)\b",
    r"\b(broken\s*feature|functionality\s*lost|cannot\s*use)\b",
    r"\b(significant\s*impact|major\s*issue|blocks\s*workflow)\b",
    r"\b(slow|timeout|performance\s*degradation)\b",
]

_MINOR_PATTERNS = [
    r"\b(typo|cosmetic|minor\s*issue|small\s*bug)\b",
    r"\b(polish|enhancement|improvement|nice\s*to\s*have)\b",
    r"\b(alignment|spacing|color|formatting)\b",
    r"\b(suggestion|request|would\s*be\s*nice)\b",
]


def _matches_any(text: str, patterns: List[str]) -> bool:
    """Check if text matches any of the regex patterns."""
    txt = text.lower()
    for pat in patterns:
        if re.search(pat, txt):
            return True
    return False


def estimate_severity(
    text: str,
    top_label: str = None,
    top_confidence: float = 0.0,
    priority: str = None
) -> str:
    """
    Estimate bug severity based on text content and classification results.
    
    Rules:
    - Critical: Data loss, security breach, production outage, system down
    - Major: Crashes, broken features, significant impact, performance issues
    - Minor: Typos, cosmetic issues, enhancements, polish
    
    Args:
        text: Bug description text
        top_label: Top predicted category (optional)
        top_confidence: Confidence score for top label (optional)
        priority: Priority level if already computed (optional)
        
    Returns:
        One of: "Critical", "Major", "Minor"
    """
    # Critical indicators
    if _matches_any(text, _CRITICAL_PATTERNS):
        return "Critical"
    
    # Priority-based escalation
    if priority == "High":
        if top_label in {"Security", "Database"}:
            return "Critical"
        return "Major"
    
    # Major indicators
    if _matches_any(text, _MAJOR_PATTERNS):
        return "Major"
    
    # Category-based severity
    if top_label:
        if top_label == "Security" and top_confidence >= 0.7:
            return "Major"
        if top_label in {"Backend", "Database", "API", "DevOps"}:
            if top_confidence >= 0.6:
                return "Major"
    
    # Minor indicators
    if _matches_any(text, _MINOR_PATTERNS):
        return "Minor"
    
    # Default based on priority or fallback
    if priority == "Low":
        return "Minor"
    
    return "Major"  # Default to Major for ambiguous cases
