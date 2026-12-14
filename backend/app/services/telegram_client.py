"""
Telegram client using Telethon.

Fetches channel info, recent posts, and discussion-group comments.
Session is persisted to <backend_root>/smap_telegram.session.
"""

from __future__ import annotations

import os
import asyncio
from typing import Optional

SESSION_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "smap_telegram"
)

# Telethon is optional — import lazily so the backend still starts without it
try:
    from telethon import TelegramClient
    from telethon.tl.functions.channels import GetFullChannelRequest
    from telethon.tl.functions.contacts import SearchRequest
    from telethon.tl.types import Channel
    from telethon.errors import (
        FloodWaitError,
        ChannelPrivateError,
        UsernameNotOccupiedError,
        UsernameInvalidError,
    )
    TELETHON_AVAILABLE = True
except ImportError:
    TELETHON_AVAILABLE = False
    FloodWaitError = type('FloodWaitError', (Exception,), {'seconds': 60})
    ChannelPrivateError = Exception
    UsernameNotOccupiedError = Exception
    UsernameInvalidError = Exception


class TelegramError(Exception):
    pass


def _require_telethon() -> None:
    if not TELETHON_AVAILABLE:
        raise TelegramError("telethon is not installed. Run: pip install telethon")


def _make_client(api_id: int, api_hash: str) -> "TelegramClient":
    _require_telethon()
    return TelegramClient(SESSION_PATH, api_id, api_hash)


async def search_telegram_channels(
    api_id: int,
    api_hash: str,
    q: str,
) -> list[dict]:
    """
    Search public Telegram channels by query.
    Returns up to 5 matching channels: [{channel_id, title, handle, avatar, subscribers}, ...]
    """
    _require_telethon()
    async with _make_client(api_id, api_hash) as client:
        if not await client.is_user_authorized():
            raise TelegramError(
                "Telegram session not authorized. Run: python -m app.services.telegram_first_login"
            )

        try:
            result = await client(SearchRequest(q=q, limit=10))
        except FloodWaitError as exc:
            raise TelegramError(f"Telegram rate limit: please wait {getattr(exc, 'seconds', 60)}s before retrying.") from exc
        except Exception as exc:
            raise TelegramError(f"Telegram search error: {exc}") from exc

        channels = []
        for chat in getattr(result, "chats", []):
            if isinstance(chat, Channel) and getattr(chat, "username", None):
                subs = getattr(chat, "participants_count", 0) or 0
                if not subs:
                    try:
                        full = await client(GetFullChannelRequest(chat))
                        subs = getattr(full.full_chat, "participants_count", 0) or 0
                    except Exception:
                        subs = 0
                channels.append({
                    "channel_id": chat.username,
                    "title": getattr(chat, "title", chat.username),
                    "handle": f"@{chat.username}",
                    "avatar": "",
                    "subscribers": subs,
                })
                if len(channels) >= 5:
                    break
        return channels


async def fetch_telegram_channel(
    api_id: int,
    api_hash: str,
    username: str,
) -> dict:
    """
    Resolve @username and return a dict with:
      channel_info, posts, comments (from discussion group if available).
    Raises TelegramError with a clear message on failure.
    """
    _require_telethon()
    username = username.lstrip("@")

    async with _make_client(api_id, api_hash) as client:
        # Check if authorised
        if not await client.is_user_authorized():
            raise TelegramError(
                "Telegram session not authorized. Run the first-login script: "
                "cd backend && python -m app.services.telegram_first_login"
            )

        try:
            entity = await client.get_entity(f"@{username}")
        except FloodWaitError as exc:
            raise TelegramError(f"Telegram rate limit: please wait {getattr(exc, 'seconds', 60)}s before retrying.") from exc
        except ChannelPrivateError as exc:
            raise TelegramError(f"Telegram channel @{username} is private or inaccessible.") from exc
        except (UsernameNotOccupiedError, UsernameInvalidError) as exc:
            raise TelegramError(f"Telegram channel @{username} does not exist.") from exc
        except Exception as exc:
            raise TelegramError(f"Channel @{username} not found: {exc}") from exc

        if not isinstance(entity, Channel):
            raise TelegramError(f"@{username} is not a channel.")

        # Full channel info
        full = await client(GetFullChannelRequest(entity))
        full_chat = full.full_chat

        subscribers = getattr(full_chat, "participants_count", 0)
        about = getattr(full_chat, "about", "")

        # Recent posts (up to 50)
        posts = []
        async for msg in client.iter_messages(entity, limit=50):
            if msg.message:
                posts.append(
                    {
                        "id": msg.id,
                        "text": msg.message,
                        "date": msg.date.isoformat() if msg.date else "",
                        "views": getattr(msg, "views", 0) or 0,
                        "forwards": getattr(msg, "forwards", 0) or 0,
                        "reactions": _count_reactions(msg),
                    }
                )

        # Discussion group comments (linked_chat_id)
        comments = []
        linked_chat_id = getattr(full_chat, "linked_chat_id", None)
        no_discussion = ""
        if linked_chat_id:
            try:
                discussion_entity = await client.get_entity(linked_chat_id)
                async for msg in client.iter_messages(discussion_entity, limit=200):
                    if msg.message and not msg.out:
                        sender_name = ""
                        try:
                            sender = await msg.get_sender()
                            if sender:
                                sender_name = getattr(sender, "first_name", "") or \
                                    getattr(sender, "username", "")
                        except Exception:
                            pass
                        comments.append(
                            {
                                "author": sender_name or "Anonymous",
                                "text": msg.message,
                                "published_at": msg.date.isoformat() if msg.date else "",
                            }
                        )
            except Exception:
                no_discussion = "Could not fetch discussion group comments."
        else:
            no_discussion = "This channel has no linked discussion group."

        # Avatar URL — Telethon can download profile photos but we skip binary here
        avatar_url = ""

        return {
            "channel": {
                "id": str(entity.id),
                "name": getattr(entity, "title", username),
                "handle": f"@{username}",
                "description": about,
                "avatar_url": avatar_url,
                "banner_url": "",
                "country": "",
                "published_at": "",
                "category": "Telegram Channel",
                "subscribers": subscribers,
                "total_views": sum(p["views"] for p in posts),
                "video_count": len(posts),
                "keywords": [],
            },
            "posts": posts,
            "comments": comments,
            "no_discussion": no_discussion,
        }


def _count_reactions(msg) -> int:
    """Sum all reaction counts on a message."""
    try:
        if msg.reactions and msg.reactions.results:
            return sum(r.count for r in msg.reactions.results)
    except Exception:
        pass
    return 0
