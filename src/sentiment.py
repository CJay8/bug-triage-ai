"""Sentiment and urgency analysis for bug reports."""
import os
import re
from typing import Dict


class SentimentAnalyzer:
    """Analyzes sentiment and urgency in bug reports."""
    
    def __init__(self, mock: bool | None = None):
        if mock is None:
            mock = os.environ.get("BUG_AI_MOCK", "0") == "1"
        self._mock = mock
        
        if self._mock:
            self._pipeline = None
        else:
            try:
                from transformers import pipeline
                # Use a lightweight sentiment model
                self._pipeline = pipeline(
                    "sentiment-analysis",
                    model="distilbert-base-uncased-finetuned-sst-2-english",
                    device=-1
                )
            except ImportError as e:
                raise ImportError(
                    "Transformers not installed. Install with 'pip install transformers'."
                ) from e
    
    def _mock_analysis(self, text: str) -> Dict:
        """Mock sentiment analysis based on keywords."""
        txt = text.lower()
        
        # Urgency detection
        urgent_keywords = [
            "urgent", "asap", "immediately", "critical", "emergency",
            "right now", "help!", "broken", "not working"
        ]
        urgency_score = sum(1 for kw in urgent_keywords if kw in txt)
        is_urgent = urgency_score >= 2
        
        # Frustration detection
        frustration_keywords = [
            "frustrated", "angry", "terrible", "horrible", "useless",
            "waste", "ridiculous", "unacceptable", "annoying", "disaster"
        ]
        frustration_score = sum(1 for kw in frustration_keywords if kw in txt)
        is_frustrated = frustration_score >= 1
        
        # Exclamation marks
        exclamations = text.count("!")
        
        # Overall sentiment
        if is_frustrated or exclamations >= 3:
            sentiment = "NEGATIVE"
            sentiment_score = 0.8
        elif is_urgent:
            sentiment = "NEGATIVE"
            sentiment_score = 0.6
        else:
            sentiment = "NEUTRAL"
            sentiment_score = 0.5
        
        return {
            "sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "is_urgent": is_urgent,
            "is_frustrated": is_frustrated,
            "urgency_indicators": urgency_score,
            "frustration_indicators": frustration_score,
            "exclamation_count": exclamations
        }
    
    def analyze(self, text: str) -> Dict:
        """
        Analyze sentiment and urgency in the text.
        
        Returns:
            Dict with keys:
            - sentiment: "POSITIVE", "NEGATIVE", or "NEUTRAL"
            - sentiment_score: Confidence score (0-1)
            - is_urgent: Boolean indicating urgency
            - is_frustrated: Boolean indicating frustration
            - urgency_indicators: Count of urgent keywords/patterns
            - frustration_indicators: Count of frustration keywords
            - exclamation_count: Number of exclamation marks
        """
        if self._mock:
            return self._mock_analysis(text)
        
        # Use model for base sentiment
        result = self._pipeline(text[:512])[0]  # Truncate to avoid token limit
        sentiment = result["label"]
        sentiment_score = result["score"]
        
        # Enhanced urgency detection
        txt = text.lower()
        urgent_patterns = [
            r"\b(urgent|asap|immediately|critical|emergency)\b",
            r"\b(right now|help!|broken|not working)\b",
            r"\b(production|live|customer[s]? affected)\b",
        ]
        urgency_indicators = sum(1 for pat in urgent_patterns if re.search(pat, txt))
        is_urgent = urgency_indicators >= 2 or "urgent" in txt
        
        # Frustration detection
        frustration_patterns = [
            r"\b(frustrated|angry|terrible|horrible|useless)\b",
            r"\b(waste|ridiculous|unacceptable|annoying|disaster)\b",
            r"\b(disappointed|fed up|sick of)\b",
        ]
        frustration_indicators = sum(1 for pat in frustration_patterns if re.search(pat, txt))
        is_frustrated = frustration_indicators >= 1
        
        exclamation_count = text.count("!")
        
        return {
            "sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "is_urgent": is_urgent,
            "is_frustrated": is_frustrated,
            "urgency_indicators": urgency_indicators,
            "frustration_indicators": frustration_indicators,
            "exclamation_count": exclamation_count
        }
