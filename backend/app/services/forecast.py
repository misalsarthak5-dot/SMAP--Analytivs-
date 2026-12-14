"""
Audience trajectory forecasting.

Takes a list of (date_str, views) pairs and returns both actuals
and a simple linear regression forecast.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

try:
    import numpy as np
    _NUMPY_AVAILABLE = True
except ImportError:
    _NUMPY_AVAILABLE = False


def _parse_date(s: str) -> Optional[datetime]:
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


def _linear_fit(ys: list[float]) -> tuple[float, float]:
    """Compute slope and intercept using pure Python or numpy."""
    n = len(ys)
    if n < 2:
        return 0.0, ys[0] if n == 1 else 0.0

    if _NUMPY_AVAILABLE:
        xs = np.arange(n, dtype=float)
        slope, intercept = np.polyfit(xs, np.array(ys, dtype=float), 1)
        return float(slope), float(intercept)

    xs = list(range(n))
    sum_x = sum(xs)
    sum_y = sum(ys)
    sum_xx = sum(x * x for x in xs)
    sum_xy = sum(x * y for x, y in zip(xs, ys))

    denom = n * sum_xx - sum_x * sum_x
    if denom == 0:
        return 0.0, sum_y / n

    slope = (n * sum_xy - sum_x * sum_y) / denom
    intercept = (sum_y - slope * sum_x) / n
    return slope, intercept


def build_trajectory(
    videos: list[dict],
    range_str: str = "30d",
) -> list[dict]:
    """
    Build the audience_trajectory list from video view data.

    Returns:
        [{"date": "YYYY-MM-DD", "views": N, "forecast": N | null}, ...]
    """
    days_map = {"24h": 1, "7d": 7, "30d": 30, "90d": 90}
    days = days_map.get(range_str, 30)
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    points: list[tuple[datetime, int]] = []
    for v in videos:
        pub = _parse_date(v.get("snippet", {}).get("publishedAt", ""))
        if pub is None or pub < cutoff:
            continue
        try:
            views = int(v.get("statistics", {}).get("viewCount", 0))
        except (TypeError, ValueError):
            views = 0
        points.append((pub, views))

    points.sort(key=lambda x: x[0])

    # Fallback to recent videos if none fall strictly within the short window
    if not points and videos:
        for v in videos[:10]:
            pub = _parse_date(v.get("snippet", {}).get("publishedAt", ""))
            if pub is None:
                continue
            try:
                views = int(v.get("statistics", {}).get("viewCount", 0))
            except (TypeError, ValueError):
                views = 0
            points.append((pub, views))
        points.sort(key=lambda x: x[0])

    if not points:
        return []

    result = [
        {"date": dt.strftime("%Y-%m-%d"), "views": views, "forecast": None}
        for dt, views in points
    ]

    if len(result) >= 3:
        ys = [float(p["views"]) for p in result]
        slope, intercept = _linear_fit(ys)

        for i, item in enumerate(result):
            item["forecast"] = max(0, int(slope * i + intercept))

        last_dt = points[-1][0]
        avg_gap = (points[-1][0] - points[0][0]) / max(len(points) - 1, 1)
        for step in (1, 2):
            future_dt = last_dt + avg_gap * step
            future_views = max(0, int(slope * (len(result) - 1 + step) + intercept))
            result.append(
                {
                    "date": future_dt.strftime("%Y-%m-%d"),
                    "views": None,
                    "forecast": future_views,
                }
            )

    return result
