"""
Comment intent classification.

Labels: POSITIVE, NEGATIVE, NEUTRAL, INQUIRY, CONSTRUCTIVE, SPAM

Uses sentiment output + lightweight heuristics (no extra model needed).
"""

from __future__ import annotations

import re

_SPAM_PATTERNS = re.compile(
    r"(?:https?://|bit\.ly|goo\.gl|t\.me|sub.*back|check.*channel|subscribe.*me|"
    r"first\s*[!😊🎉]{0,3}$|([a-zA-Z0-9])\1{4,})",
    re.IGNORECASE,
)

_QUESTION_RE = re.compile(
    r"\b(what|when|where|who|why|how|is|are|was|were|does|do|did|can|could|would|will)\b.*\?",
    re.IGNORECASE,
)

_CONSTRUCTIVE_RE = re.compile(
    r"\b(suggest|maybe|consider|should|could|improve|better|issue|problem|bug|"
    r"disagree|however|but |although|critique|feedback|correction)\b",
    re.IGNORECASE,
)


def classify(text: str, sentiment_label: str = "neutral", sentiment: str = "") -> str:
    """
    Return one of: POSITIVE, NEGATIVE, NEUTRAL, INQUIRY, CONSTRUCTIVE, SPAM
    """
    label = sentiment or sentiment_label
    # 1. Spam check first (highest priority)
    if _SPAM_PATTERNS.search(text):
        return "SPAM"

    # 2. Question detection
    is_question = bool(_QUESTION_RE.search(text)) or text.strip().endswith("?")
    if is_question:
        return "INQUIRY"

    # 3. Constructive (criticism or suggestions without obvious hostility)
    if _CONSTRUCTIVE_RE.search(text) and label != "positive":
        return "CONSTRUCTIVE"

    # 4. Fall back to sentiment
    mapping = {
        "positive": "POSITIVE",
        "neutral":  "NEUTRAL",
        "negative": "NEGATIVE",
    }
    return mapping.get(label, "NEUTRAL")


def classify_batch(texts: list[str], sentiment_labels: list[str]) -> list[str]:
    return [classify(t, s) for t, s in zip(texts, sentiment_labels)]


# Alias for convenience
classify_comment = classify

