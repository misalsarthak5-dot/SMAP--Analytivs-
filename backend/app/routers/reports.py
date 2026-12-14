"""
Report export endpoint: JSON or CSV.

GET /api/report
  ?source=youtube|telegram
  &query=<text>
  &range=30d
  &format=json|csv
"""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse, JSONResponse

from ..config import settings
from ..mock_data import get_mock_dashboard

router = APIRouter()


@router.get("/report")
async def get_report(
    source: str = Query("youtube"),
    query: str = Query(""),
    range: str = Query("30d"),
    format: str = Query("json", pattern="^(json|csv)$"),
):
    # Reuse the cached dashboard if possible, else mock
    from .. import cache as _cache
    cache_key = f"{source}:{query}:{range}:quick"
    cached = _cache.get(cache_key)

    if cached:
        # Pydantic model → dict
        data = cached.model_dump() if hasattr(cached, "model_dump") else dict(cached)
    else:
        data = get_mock_dashboard(source)

    if format == "json":
        return JSONResponse(content=data)

    # CSV: flatten top-level scalar fields + KPIs
    output = io.StringIO()
    writer = csv.writer(output)

    # Header block
    writer.writerow(["SMAP Export", datetime.now(timezone.utc).isoformat()])
    writer.writerow([])

    # Channel
    ch = data.get("channel", {})
    writer.writerow(["CHANNEL"])
    for key, val in ch.items():
        writer.writerow([key, val])
    writer.writerow([])

    # KPIs
    writer.writerow(["KPIs"])
    kpis = data.get("kpis", {})
    for metric, vals in kpis.items():
        if isinstance(vals, dict):
            for k, v in vals.items():
                writer.writerow([f"{metric}.{k}", v])
        else:
            writer.writerow([metric, vals])
    writer.writerow([])

    # Sentiment
    writer.writerow(["SENTIMENT"])
    for k, v in data.get("sentiment", {}).items():
        writer.writerow([k, v])
    writer.writerow([])

    # Comments
    writer.writerow(["COMMENTS"])
    writer.writerow(["author", "handle", "text", "intent", "sentiment", "published_at"])
    for c in data.get("comments", []):
        writer.writerow([
            c.get("author"), c.get("handle"), c.get("text"),
            c.get("intent"), c.get("sentiment"), c.get("published_at"),
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=smap_report.csv"},
    )
