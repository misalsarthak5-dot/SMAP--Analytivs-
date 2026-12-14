"""
YouTube-specific sub-endpoints: channel snapshot history.
"""

from __future__ import annotations

from fastapi import APIRouter, Query
from ..db import get_history

router = APIRouter()


@router.get("/channel/{channel_id}/history")
async def channel_history(
    channel_id: str,
    limit: int = Query(90, ge=1, le=365),
):
    rows = await get_history(channel_id, limit=limit)
    return {"channel_id": channel_id, "snapshots": rows}

