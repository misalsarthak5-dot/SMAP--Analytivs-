"""
High-Repetition Inquiry detection.

Clusters question comments by TF-IDF + cosine similarity,
finds the largest cluster, and returns a template-based suggested reply.
"""

from __future__ import annotations

import re
from typing import Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

_QUESTION_RE = re.compile(
    r"\b(what|when|where|who|why|how|is|are|was|were|does|do|did|can|could|would|will)\b.*\?",
    re.IGNORECASE,
)


def _is_question(text: str) -> bool:
    return bool(_QUESTION_RE.search(text)) or text.strip().endswith("?")


def find_top_inquiry(comments: list[str], threshold: float = 0.45) -> Optional[dict]:
    """
    From a list of comment texts, find the most-repeated question.

    Args:
        comments: flat list of comment strings
        threshold: cosine-similarity threshold to group questions into a cluster

    Returns:
        {"question": str, "count": int, "suggested_reply": str} or None
    """
    questions = [c for c in comments if _is_question(c)]
    if len(questions) < 2:
        return None

    # Vectorise
    try:
        vectorizer = TfidfVectorizer(max_features=500, stop_words="english")
        tfidf = vectorizer.fit_transform(questions)
    except ValueError:
        return None

    # Similarity matrix
    sim = cosine_similarity(tfidf)

    # Greedy cluster: find index with most neighbours above threshold
    n = len(questions)
    best_idx = 0
    best_count = 0
    best_members: list[int] = []

    for i in range(n):
        members = [j for j in range(n) if sim[i, j] >= threshold]
        if len(members) > best_count:
            best_count = len(members)
            best_idx = i
            best_members = members

    if best_count < 2:
        return None

    representative = questions[best_idx]
    suggested_reply = _make_reply(representative)

    return {
        "question": representative,
        "count": best_count,
        "suggested_reply": suggested_reply,
    }


_REPLY_TEMPLATES = [
    "Great question! We cover this in depth in our latest video — check it out for the full breakdown.",
    "Thanks for asking! This is something we address in our recent content. Have you watched our latest upload?",
    "Excellent question! We explore this topic thoroughly in our recent analysis — link in the description.",
    "We hear this question a lot! Our most recent video dives into exactly this — hope it helps!",
]

_reply_index = 0


def _make_reply(question: str) -> str:
    global _reply_index
    reply = _REPLY_TEMPLATES[_reply_index % len(_REPLY_TEMPLATES)]
    _reply_index += 1
    return reply
