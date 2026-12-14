"""
Geographic distribution estimation.

Since YouTube does not expose commenter location, we estimate from:
  - Detected comment language (via langdetect)
  - Channel's declared country (from API)

Returns distribution with geo_is_estimated = True always.
"""

from __future__ import annotations

from collections import Counter
from typing import Optional

try:
    from langdetect import detect, LangDetectException
    _LANGDETECT_AVAILABLE = True
except ImportError:
    _LANGDETECT_AVAILABLE = False

# Language code → region label
_LANG_REGION: dict[str, str] = {
    "en": "United States",
    "hi": "India",
    "de": "Germany",
    "fr": "France",
    "es": "Latin America / Spain",
    "pt": "Brazil / Portugal",
    "ja": "Japan",
    "ko": "South Korea",
    "zh-cn": "China",
    "zh-tw": "Taiwan",
    "ar": "Middle East",
    "ru": "Russia",
    "it": "Italy",
    "nl": "Netherlands",
    "pl": "Poland",
    "tr": "Turkey",
    "id": "Indonesia",
    "vi": "Vietnam",
    "th": "Thailand",
    "sv": "Sweden",
}

# Channel country ISO → region label
_COUNTRY_REGION: dict[str, str] = {
    "US": "United States",
    "IN": "India",
    "DE": "Germany",
    "GB": "United Kingdom",
    "FR": "France",
    "CA": "Canada",
    "AU": "Australia",
    "BR": "Brazil / Portugal",
    "JP": "Japan",
    "KR": "South Korea",
    "MX": "Latin America / Spain",
}


def _detect_lang(text: str) -> Optional[str]:
    if not _LANGDETECT_AVAILABLE or len(text.strip()) < 10:
        return None
    try:
        return detect(text)
    except Exception:
        return None


def estimate(
    comment_texts: list[str],
    channel_country: str = "",
) -> dict:
    """
    Returns:
    {
        "estimated": True,
        "distribution": [{"region": str, "pct": float}, ...],
        "peak_window": str   (computed separately in metrics.py)
    }
    """
    region_counter: Counter = Counter()

    # Seed with channel country
    if channel_country and channel_country.upper() in _COUNTRY_REGION:
        region_counter[_COUNTRY_REGION[channel_country.upper()]] += 2  # small prior

    # Detect language per comment
    for text in comment_texts:
        lang = _detect_lang(text)
        if lang:
            region = _LANG_REGION.get(lang, "Rest of World")
            region_counter[region] += 1

    if not region_counter:
        return {
            "estimated": True,
            "distribution": [{"region": "Unknown", "pct": 100.0}],
        }

    total = sum(region_counter.values())
    distribution = [
        {"region": region, "pct": round(count / total * 100, 1)}
        for region, count in region_counter.most_common(6)
    ]

    # Absorb rounding into "Rest of World" bucket without creating duplicate region keys
    top_pct = round(sum(d["pct"] for d in distribution), 1)
    if top_pct < 100.0:
        remainder = round(100.0 - top_pct, 1)
        existing_row = next((d for d in distribution if d["region"] == "Rest of World"), None)
        if existing_row is not None:
            existing_row["pct"] = round(existing_row["pct"] + remainder, 1)
        else:
            distribution.append({"region": "Rest of World", "pct": remainder})

    return {
        "estimated": True,
        "distribution": distribution,
    }
