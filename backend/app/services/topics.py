"""
Topic extraction using YAKE (keyword extraction).

Returns hashtag-style chips with occurrence counts.
"""

from __future__ import annotations

import re
from collections import Counter

try:
    import yake as _yake
    _YAKE_AVAILABLE = True
except ImportError:
    _YAKE_AVAILABLE = False


def _slugify(phrase: str) -> str:
    """Convert a keyphrase to a #HashTag style string."""
    words = re.sub(r"[^a-zA-Z0-9 ]", "", phrase).split()
    return "#" + "".join(w.capitalize() for w in words if w)


def extract(texts: list[str], top_n: int = 12, dedup_threshold: float = 0.7) -> list[dict]:
    """
    Extract top keyphrases from a corpus of comment texts.

    Returns:
        [{"tag": "#Keyword", "count": N}, ...]  sorted by count desc
    """
    if not texts:
        return []

    corpus = " ".join(texts)

    if _YAKE_AVAILABLE:
        kw_extractor = _yake.KeywordExtractor(
            lan="en",
            n=2,           # max ngram size
            dedupLim=dedup_threshold,
            dedupFunc="seqm",
            windowsSize=1,
            top=top_n * 2, # over-extract then filter
        )
        raw = kw_extractor.extract_keywords(corpus)
        # raw = [(keyphrase, score)] — lower score = more relevant
        phrases = [kw for kw, _score in raw]
    else:
        # Fallback: simple word-frequency on cleaned tokens
        tokens = re.findall(r"\b[a-zA-Z]{4,}\b", corpus)
        STOPWORDS = {
            "this", "that", "with", "from", "have", "been", "they",
            "your", "about", "just", "like", "more", "also", "very",
            "what", "when", "where", "which", "their", "there", "these",
        }
        phrases = [t.lower() for t in tokens if t.lower() not in STOPWORDS]

    # Count per-document occurrences for the top phrases
    phrase_set = phrases[:top_n]
    counter: Counter = Counter()
    for doc in texts:
        doc_lower = doc.lower()
        for phrase in phrase_set:
            if phrase.lower() in doc_lower:
                counter[phrase] += 1

    # Deduplicate by slugified form
    seen_slugs: set[str] = set()
    result: list[dict] = []
    for phrase, count in counter.most_common(top_n):
        slug = _slugify(phrase)
        if slug not in seen_slugs and len(slug) > 2:
            seen_slugs.add(slug)
            result.append({"tag": slug, "count": count})

    return result
