"""SQLite persistence for channel snapshots (subscriber/view/video deltas)."""

from __future__ import annotations

import asyncio
import os
import sqlite3
from datetime import datetime, timezone
from typing import Optional

try:
    import aiosqlite
    _AIOSQLITE_AVAILABLE = True
except ImportError:
    _AIOSQLITE_AVAILABLE = False

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "smap.db")


def _sync_init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS snapshots (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id  TEXT    NOT NULL,
                source      TEXT    NOT NULL DEFAULT 'youtube',
                timestamp   TEXT    NOT NULL,
                subscribers INTEGER NOT NULL DEFAULT 0,
                total_views INTEGER NOT NULL DEFAULT 0,
                video_count INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_snapshots_channel ON snapshots(channel_id, timestamp)"
        )
        conn.commit()


async def init_db() -> None:
    if _AIOSQLITE_AVAILABLE:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS snapshots (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    channel_id  TEXT    NOT NULL,
                    source      TEXT    NOT NULL DEFAULT 'youtube',
                    timestamp   TEXT    NOT NULL,
                    subscribers INTEGER NOT NULL DEFAULT 0,
                    total_views INTEGER NOT NULL DEFAULT 0,
                    video_count INTEGER NOT NULL DEFAULT 0
                )
            """)
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_snapshots_channel ON snapshots(channel_id, timestamp)"
            )
            await db.commit()
    else:
        await asyncio.to_thread(_sync_init_db)


def _sync_save_snapshot(channel_id: str, subscribers: int, total_views: int, video_count: int, source: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO snapshots (channel_id, source, timestamp, subscribers, total_views, video_count)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                channel_id,
                source,
                datetime.now(timezone.utc).isoformat(),
                subscribers,
                total_views,
                video_count,
            ),
        )
        conn.commit()


async def save_snapshot(
    channel_id: str,
    subscribers: int,
    total_views: int,
    video_count: int,
    source: str = "youtube",
) -> None:
    if _AIOSQLITE_AVAILABLE:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                """INSERT INTO snapshots (channel_id, source, timestamp, subscribers, total_views, video_count)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    channel_id,
                    source,
                    datetime.now(timezone.utc).isoformat(),
                    subscribers,
                    total_views,
                    video_count,
                ),
            )
            await db.commit()
    else:
        await asyncio.to_thread(_sync_save_snapshot, channel_id, subscribers, total_views, video_count, source)


def _sync_get_previous_snapshot(channel_id: str) -> Optional[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            """SELECT * FROM snapshots WHERE channel_id = ?
               ORDER BY timestamp DESC LIMIT 2""",
            (channel_id,),
        )
        rows = cur.fetchall()
    if len(rows) < 2:
        return None
    return dict(rows[1])


async def get_previous_snapshot(channel_id: str) -> Optional[dict]:
    """Return the second-most-recent snapshot for delta calculations."""
    if _AIOSQLITE_AVAILABLE:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT * FROM snapshots WHERE channel_id = ?
                   ORDER BY timestamp DESC LIMIT 2""",
                (channel_id,),
            ) as cursor:
                rows = await cursor.fetchall()
        if len(rows) < 2:
            return None
        return dict(rows[1])
    else:
        return await asyncio.to_thread(_sync_get_previous_snapshot, channel_id)


def _sync_get_history(channel_id: str, limit: int = 90) -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            """SELECT * FROM snapshots WHERE channel_id = ?
               ORDER BY timestamp DESC LIMIT ?""",
            (channel_id, limit),
        )
        rows = cur.fetchall()
    return [dict(r) for r in reversed(rows)]


async def get_history(channel_id: str, limit: int = 90) -> list[dict]:
    """Return up to `limit` snapshots ordered oldest-first."""
    if _AIOSQLITE_AVAILABLE:
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT * FROM snapshots WHERE channel_id = ?
                   ORDER BY timestamp DESC LIMIT ?""",
                (channel_id, limit),
            ) as cursor:
                rows = await cursor.fetchall()
        return [dict(r) for r in reversed(rows)]
    else:
        return await asyncio.to_thread(_sync_get_history, channel_id, limit)


# Ensure tables exist immediately on import
try:
    _sync_init_db()
except Exception:
    pass

