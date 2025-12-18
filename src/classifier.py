from typing import Dict, List
import os


class ZeroShotClassifier:
    """A thin wrapper around the Hugging Face zero-shot classification pipeline.

    Supports a mock mode via environment variable `BUG_AI_MOCK=1` for fast tests.
    """

    def __init__(self, model_name: str = "facebook/bart-large-mnli", mock: bool | None = None) -> None:
        if mock is None:
            mock = os.environ.get("BUG_AI_MOCK", "0") == "1"
        self._mock = mock

        if self._mock:
            self._pipeline = None
        else:
            # Import transformers lazily to avoid dependency in mock mode
            try:
                from transformers import pipeline  # type: ignore
            except ImportError as e:
                raise ImportError(
                    "Transformers not installed. Install with 'pip install transformers'."
                ) from e
            # Use CPU by default (device=-1). If GPU is available, pipeline will select it automatically
            # when using device index >=0, but we keep -1 to avoid platform-specific issues.
            self._pipeline = pipeline(
                "zero-shot-classification",
                model=model_name,
                device=-1,
            )

    def _mock_scores(self, text: str, candidate_labels: List[str]) -> Dict:
        t = text.lower()
        scores = {label: 0.1 for label in candidate_labels}

        def bump(lbl: str, val: float):
            if lbl in scores:
                scores[lbl] = max(scores[lbl], val)

        # Simple heuristics
        if any(k in t for k in ["crash", "exception", "fatal", "panic", "data loss"]):
            bump("Backend", 0.7)
            bump("Testing", 0.6)
            bump("UI/UX", 0.4)
        if any(k in t for k in ["slow", "timeout", "latency", "lag", "hang"]):
            bump("Performance", 0.8)
        if any(k in t for k in ["sql", "xss", "token", "secret", "csrf", "ssrf"]):
            bump("Security", 0.9)
        if "api" in t:
            bump("API", 0.7)
        if any(k in t for k in ["database", "db", "deadlock", "migration"]):
            bump("Database", 0.7)
        if any(k in t for k in ["kubernetes", "docker", "deploy", "rollout"]):
            bump("DevOps", 0.7)
        if any(k in t for k in ["aria", "accessibility", "screen reader"]):
            bump("Accessibility", 0.7)
        if any(k in t for k in ["typo", "spacing", "alignment", "color", "cosmetic"]):
            bump("UI/UX", 0.6)

        # Normalize and sort
        labels_sorted = sorted(candidate_labels, key=lambda l: scores[l], reverse=True)
        return {
            "sequence": text,
            "labels": labels_sorted,
            "scores": [scores[l] for l in labels_sorted],
        }

    def classify(
        self,
        text: str,
        candidate_labels: List[str],
        hypothesis_template: str = "This issue is related to {}.",
        multi_label: bool = True,
    ) -> Dict:
        """
        Run zero-shot classification on the given text.

        Returns a dict containing keys: 'sequence', 'labels', 'scores'.
        """
        if self._mock:
            return self._mock_scores(text, candidate_labels)

        result = self._pipeline(
            text,
            candidate_labels=candidate_labels,
            hypothesis_template=hypothesis_template,
            multi_label=multi_label,
        )
        return {
            "sequence": result.get("sequence", text),
            "labels": result.get("labels", []),
            "scores": result.get("scores", []),
        }
