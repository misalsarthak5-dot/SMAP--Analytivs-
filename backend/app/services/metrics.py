"""
Metric computations: engagement rate, avg views, cadence,
release velocity, peak heat window.
"""

from __future__ import annotations

import math
from collections import Counter
from datetime import datetime, timezone, timedelta
from typing import Optional


# ── engagement rate ───────────────────────────────────────────────────────────

def engagement_rate(videos: list[dict]) -> float:
    """
    (likes + comments) / views, averaged over all supplied video dicts.
    """
    total_views = 0
    total_interactions = 0
    for v in videos:
        stats = v.get("statistics", {})
        try:
            views = int(stats.get("viewCount", 0))
            likes = int(stats.get("likeCount", 0))
            cmnts = int(stats.get("commentCount", 0))
        except (TypeError, ValueError):
            continue
        total_views += views
        total_interactions += likes + cmnts
    if total_views == 0:
        return 0.0
    return round(total_interactions / total_views, 4)


# ── avg views per upload ──────────────────────────────────────────────────────

def avg_views_per_upload(total_views: int, video_count: int) -> float:
    if video_count == 0:
        return 0.0
    return round(total_views / video_count, 1)


# ── upload cadence ────────────────────────────────────────────────────────────

def _parse_dt(s: str) -> Optional[datetime]:
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace('Z', '+00:00'))
        return dt.astimezone(timezone.utc)
    except Exception:
        for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(s, fmt)
                return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt
            except ValueError:
                continue
    return None


def upload_cadence(videos: list[dict], video_count: int) -> str:
    """
    Compute human-readable upload cadence (e.g. "~2.1 uploads/week").
    Uses publish dates of the supplied videos as a sample.
    """
    dates = []
    for v in videos:
        pub = _parse_dt(v.get("snippet", {}).get("publishedAt", ""))
        if pub:
            dates.append(pub)

    if len(dates) < 2:
        return f"{video_count} videos"

    dates.sort()
    span_days = (dates[-1] - dates[0]).days or 1
    uploads_per_week = len(dates) / (span_days / 7)
    return f"~{uploads_per_week:.1f} uploads/week"


# ── release velocity ──────────────────────────────────────────────────────────

def release_velocity(videos: list[dict], top_n: int = 4) -> list[dict]:
    """
    For the most recent top_n videos, compute:
      - views_per_day  (views / days since publish)
      - vs_avg_pct     (% difference vs channel average views/day)
    """
    now = datetime.now(timezone.utc)
    items = []
    for v in videos:
        stats = v.get("statistics", {})
        snippet = v.get("snippet", {})
        pub = _parse_dt(snippet.get("publishedAt", ""))
        if pub is None:
            continue
        try:
            views = int(stats.get("viewCount", 0))
        except (TypeError, ValueError):
            views = 0
        days = max((now - pub).days, 1)
        vpd = round(views / days, 1)
        items.append(
            {
                "title": snippet.get("title", ""),
                "published_at": pub.strftime("%Y-%m-%d"),
                "views": views,
                "views_per_day": vpd,
                "_pub": pub,
            }
        )

    # Sort newest first
    items.sort(key=lambda x: x["_pub"], reverse=True)
    sample = items[:top_n]

    if not sample:
        return []

    # Channel average views/day across all supplied videos
    all_vpd = [x["views_per_day"] for x in items if x["views_per_day"] > 0]
    avg_vpd = sum(all_vpd) / len(all_vpd) if all_vpd else 1.0

    result = []
    for i, item in enumerate(sample):
        vs_avg = round((item["views_per_day"] - avg_vpd) / max(avg_vpd, 1) * 100, 1)
        result.append(
            {
                "number": i + 1,         # sequence position (newest=1)
                "title": item["title"],
                "views": item["views"],
                "views_per_day": item["views_per_day"],
                "vs_avg_pct": vs_avg,
            }
        )
    return result


# ── peak heat window ──────────────────────────────────────────────────────────

def peak_heat_window(comment_timestamps: list[str]) -> str:
    """
    Given a list of ISO-8601 comment timestamps (UTC), find the
    most active 4-hour window and return it as "HH:00 – HH:00 UTC".
    """
    hours: list[int] = []
    for ts in comment_timestamps:
        dt = _parse_dt(ts)
        if dt:
            hours.append(dt.hour)

    if not hours:
        return "N/A"

    counter = Counter(hours)

    # Sliding 4-hour window (wrap-around)
    best_start = 0
    best_count = 0
    for start in range(24):
        window = sum(counter.get((start + offset) % 24, 0) for offset in range(4))
        if window > best_count:
            best_count = window
            best_start = start

    end_hour = (best_start + 4) % 24
    return f"{best_start:02d}:00 – {end_hour:02d}:00 UTC"
