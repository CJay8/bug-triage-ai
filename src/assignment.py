"""Team assignment suggestions based on bug categories."""
from typing import Dict, List, Optional


# Default team/category mappings
DEFAULT_TEAM_ASSIGNMENTS = {
    "UI/UX": ["Frontend Team", "Design Team"],
    "Backend": ["Backend Team", "Infrastructure Team"],
    "Performance": ["Backend Team", "Performance Team"],
    "Security": ["Security Team", "Backend Team"],
    "Database": ["Data Team", "Backend Team"],
    "API": ["API Team", "Backend Team"],
    "DevOps": ["DevOps Team", "Infrastructure Team"],
    "Accessibility": ["Frontend Team", "Accessibility Team"],
    "Documentation": ["Documentation Team", "Technical Writing"],
    "Testing": ["QA Team", "Testing Team"],
}

# Priority-based escalation
ESCALATION_MAP = {
    "High": ["Team Lead", "Engineering Manager"],
    "Medium": ["Senior Engineer"],
    "Low": ["Junior Engineer", "Contractor"],
}


def suggest_assignment(
    top_labels: List[str],
    top_scores: List[float],
    priority: str = "Medium",
    severity: str = "Major",
    custom_mapping: Optional[Dict[str, List[str]]] = None
) -> Dict:
    """
    Suggest team/engineer assignments based on classification results.
    
    Args:
        top_labels: List of predicted categories
        top_scores: Confidence scores for each label
        priority: Bug priority level
        severity: Bug severity level
        custom_mapping: Optional custom category-to-team mapping
        
    Returns:
        Dict with 'primary_team', 'secondary_teams', 'escalate_to', 'confidence'
    """
    mapping = custom_mapping if custom_mapping else DEFAULT_TEAM_ASSIGNMENTS
    
    if not top_labels:
        return {
            "primary_team": "Unassigned",
            "secondary_teams": [],
            "escalate_to": [],
            "confidence": 0.0
        }
    
    # Primary assignment based on top label
    primary_label = top_labels[0]
    primary_confidence = top_scores[0] if top_scores else 0.0
    primary_teams = mapping.get(primary_label, ["General Engineering"])
    primary_team = primary_teams[0]
    
    # Secondary teams from other high-confidence labels
    secondary_teams = []
    for label, score in zip(top_labels[1:], top_scores[1:]):
        if score >= 0.6:  # High confidence threshold
            teams = mapping.get(label, [])
            for team in teams:
                if team != primary_team and team not in secondary_teams:
                    secondary_teams.append(team)
    
    # Escalation based on priority and severity
    escalate_to = []
    if priority == "High" or severity == "Critical":
        escalate_to.extend(ESCALATION_MAP.get("High", []))
    elif priority == "Medium" and severity == "Major":
        escalate_to.extend(ESCALATION_MAP.get("Medium", []))
    
    # Remove duplicates while preserving order
    escalate_to = list(dict.fromkeys(escalate_to))
    
    return {
        "primary_team": primary_team,
        "secondary_teams": secondary_teams[:2],  # Limit to 2
        "escalate_to": escalate_to,
        "confidence": primary_confidence
    }


def format_assignment(assignment: Dict) -> str:
    """Format assignment dict as human-readable string."""
    parts = [f"Primary: {assignment['primary_team']}"]
    
    if assignment.get("secondary_teams"):
        parts.append(f"CC: {', '.join(assignment['secondary_teams'])}")
    
    if assignment.get("escalate_to"):
        parts.append(f"Escalate to: {', '.join(assignment['escalate_to'])}")
    
    return " | ".join(parts)
