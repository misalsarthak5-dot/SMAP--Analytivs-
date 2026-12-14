"""
YouTube Data API v3 client.

Resolution order (cheapest quota first):
  1. Channel ID starting with UC…  → channels.list(id=…)
  2. YouTube URL                   → extract channel ID or handle
  3. @handle                       → channels.list(forHandle=…)
  4. Plain name                    → search.list (100 quota units — last resort)
"""

from __future__ import annotations

import re
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Optional

try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    class HttpError(Exception):
        resp = type('Resp', (), {'status': 500})()

    def build(*args, **kwargs):
        raise ValueError(
            "google-api-python-client is not installed. "
            "Please run: pip install -r requirements.txt"
        )


# ── helpers ──────────────────────────────────────────────────────────────────

def _fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def _parse_url(query: str) -> Optional[str]:
    """Extract channel ID or @handle from a YouTube URL."""
    patterns = [
        r"youtube\.com/channel/([UC][A-Za-z0-9_-]{20,})",
        r"youtube\.com/@([\w.-]+)",
        r"youtube\.com/c/([\w.-]+)",
        r"youtube\.com/user/([\w.-]+)",
    ]
    for pat in patterns:
        m = re.search(pat, query)
        if m:
            token = m.group(1)
            if token.startswith("UC"):
                return token         # It's a channel ID
            return f"@{token}"       # Treat as handle
    return None


def _build_client(api_key: str):
    return build("youtube", "v3", developerKey=api_key, cache_discovery=False)


# ── channel resolution ────────────────────────────────────────────────────────

def resolve_channel(api_key: str, query: str) -> dict:
    """
    Resolve *query* to a channel resource dict (snippet + statistics + branding).
    Raises ValueError with a user-readable message on failure.
    """
    yt = _build_client(api_key)
    query = query.strip()

    # 1. Bare channel ID
    if re.match(r"^UC[A-Za-z0-9_-]{20,}$", query):
        return _fetch_channel_by_id(yt, query)

    # 2. URL — extract ID or handle
    if "youtube.com" in query or "youtu.be" in query:
        token = _parse_url(query)
        if token:
            if token.startswith("UC"):
                return _fetch_channel_by_id(yt, token)
            return _fetch_channel_by_handle(yt, token.lstrip("@"))
        raise ValueError(f"Could not parse YouTube URL: {query!r}")

    # 3. @handle
    if query.startswith("@"):
        return _fetch_channel_by_handle(yt, query.lstrip("@"))

    # 4. Plain name search (100 quota)
    return _fetch_channel_by_search(yt, query)


def search_channels(api_key: str, q: str) -> list[dict]:
    """
    Search for channels by query string and return top 5 matching channels:
    [{"channel_id": str, "title": str, "handle": str, "avatar": str, "subscribers": int}, ...]
    """
    if not q or not api_key:
        return []
    yt = _build_client(api_key)
    try:
        resp = yt.search().list(
            part="snippet",
            q=q.strip(),
            type="channel",
            maxResults=5,
        ).execute()
    except HttpError as e:
        _raise_http(e)
    except Exception:
        return []

    items = resp.get("items", [])
    if not items:
        return []

    channel_ids = [it["id"]["channelId"] for it in items if "channelId" in it.get("id", {})]
    if not channel_ids:
        return []

    try:
        c_resp = yt.channels().list(
            part="snippet,statistics",
            id=",".join(channel_ids),
            maxResults=5,
        ).execute()
        results = []
        for ch in c_resp.get("items", []):
            snip = ch.get("snippet", {})
            stats = ch.get("statistics", {})
            custom_url = snip.get("customUrl", "")
            if custom_url:
                handle = custom_url if custom_url.startswith("@") else f"@{custom_url}"
            else:
                handle = f"@{snip.get('title', '').lower().replace(' ', '_')}"
            avatar = snip.get("thumbnails", {}).get("default", {}).get("url", "")
            subs = int(stats.get("subscriberCount", 0))
            results.append({
                "channel_id": ch.get("id", ""),
                "title": snip.get("title", ""),
                "handle": handle,
                "avatar": avatar,
                "subscribers": subs,
            })
        return results
    except Exception:
        results = []
        for it in items:
            cid = it.get("id", {}).get("channelId", "")
            snip = it.get("snippet", {})
            results.append({
                "channel_id": cid,
                "title": snip.get("title", ""),
                "handle": f"@{snip.get('title', '').lower().replace(' ', '_')}",
                "avatar": snip.get("thumbnails", {}).get("default", {}).get("url", ""),
                "subscribers": 0,
            })
        return results



def _fetch_channel_by_id(yt, channel_id: str) -> dict:
    try:
        resp = yt.channels().list(
            part="snippet,statistics,brandingSettings,topicDetails,contentDetails",
            id=channel_id,
            maxResults=1,
        ).execute()
    except HttpError as e:
        _raise_http(e)
    items = resp.get("items", [])
    if not items:
        raise ValueError(f"Channel not found: {channel_id!r}")
    return items[0]


def _fetch_channel_by_handle(yt, handle: str) -> dict:
    try:
        resp = yt.channels().list(
            part="snippet,statistics,brandingSettings,topicDetails,contentDetails",
            forHandle=handle,
            maxResults=1,
        ).execute()
    except HttpError as e:
        _raise_http(e)
    items = resp.get("items", [])
    if not items:
        raise ValueError(f"Channel not found for handle @{handle!r}")
    return items[0]


def _fetch_channel_by_search(yt, name: str) -> dict:
    try:
        search_resp = yt.search().list(
            part="snippet",
            q=name,
            type="channel",
            maxResults=1,
        ).execute()
    except HttpError as e:
        _raise_http(e)
    items = search_resp.get("items", [])
    if not items:
        raise ValueError(f"No channel found for query {name!r}")
    channel_id = items[0]["snippet"]["channelId"]
    return _fetch_channel_by_id(yt, channel_id)


def _raise_http(e: HttpError) -> None:
    if e.resp.status == 403:
        raise ValueError(
            "YouTube API quota exceeded or access denied. "
            "Check your API key and quota limits."
        )
    if e.resp.status == 404:
        raise ValueError("Channel not found.")
    raise ValueError(f"YouTube API error {e.resp.status}: {e}")


# ── uploads + videos ──────────────────────────────────────────────────────────

def fetch_uploads(api_key: str, uploads_playlist_id: str, max_results: int = 50) -> list[dict]:
    """Return up to max_results video stubs from the uploads playlist."""
    yt = _build_client(api_key)
    items = []
    page_token = None
    while len(items) < max_results:
        batch = min(50, max_results - len(items))
        try:
            resp = yt.playlistItems().list(
                part="snippet,contentDetails",
                playlistId=uploads_playlist_id,
                maxResults=batch,
                pageToken=page_token,
            ).execute()
        except HttpError as e:
            _raise_http(e)
        items.extend(resp.get("items", []))
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return items


def fetch_video_details(api_key: str, video_ids: list[str]) -> list[dict]:
    """Fetch statistics + snippets for up to 50 video IDs per call."""
    yt = _build_client(api_key)
    all_items = []
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i : i + 50]
        try:
            resp = yt.videos().list(
                part="snippet,statistics,contentDetails",
                id=",".join(chunk),
            ).execute()
        except HttpError as e:
            _raise_http(e)
        all_items.extend(resp.get("items", []))
    return all_items


# ── comments ──────────────────────────────────────────────────────────────────

def _fetch_comments_for_single_video(
    api_key: str,
    vid_id: str,
    per_video: int,
) -> list[dict]:
    """Fetch top-level comments for a single video."""
    yt = _build_client(api_key)
    collected_comments: list[dict] = []
    page_token = None
    collected = 0

    while collected < per_video:
        batch = min(100, per_video - collected)
        try:
            resp = yt.commentThreads().list(
                part="snippet",
                videoId=vid_id,
                maxResults=batch,
                pageToken=page_token,
                textFormat="plainText",
            ).execute()
        except HttpError as e:
            if getattr(e, "resp", None) and getattr(e.resp, "status", None) in (400, 403, 404):
                # Comments disabled or video private/unavailable
                break
            break
        except Exception:
            break

        items = resp.get("items", [])
        if not items:
            break

        for thread in items:
            top_comment = thread.get("snippet", {}).get("topLevelComment", {})
            c_id = top_comment.get("id", "")
            snip = top_comment.get("snippet", {})
            text = (snip.get("textDisplay", "") or "").strip()
            if text:
                collected_comments.append(
                    {
                        "id": c_id,
                        "video_id": vid_id,
                        "author": snip.get("authorDisplayName", "Anonymous"),
                        "text": text,
                        "published_at": snip.get("publishedAt", ""),
                        "like_count": snip.get("likeCount", 0),
                    }
                )
                collected += 1

        page_token = resp.get("nextPageToken")
        if not page_token:
            break

    return collected_comments


def deduplicate_comments(comments: list[dict]) -> list[dict]:
    """Deduplicate comments by normalized text, keeping the first occurrence."""
    seen = set()
    deduped = []
    for c in comments:
        norm = c.get("text", "").strip().lower()
        if norm and norm not in seen:
            seen.add(norm)
            deduped.append(c)
        elif not norm:
            deduped.append(c)
    return deduped


def fetch_comments(
    api_key: str,
    video_ids: list[str],
    per_video: int = 40,
) -> list[dict]:
    """
    Fetch top-level comments for each video in video_ids concurrently (up to 5 workers).
    Returns a deduplicated list of comment snippet dicts.
    """
    if not video_ids:
        return []

    all_comments: list[dict] = []
    max_workers = min(5, len(video_ids))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_fetch_comments_for_single_video, api_key, vid_id, per_video): vid_id
            for vid_id in video_ids
        }
        for f in as_completed(futures):
            try:
                comments = f.result()
                all_comments.extend(comments)
            except Exception:
                pass

    return deduplicate_comments(all_comments)


# ── top-level fetch orchestrator ──────────────────────────────────────────────

def fetch_channel_data(
    api_key: str,
    query: str,
    depth: str = "quick",
) -> dict:
    """
    Resolve + fetch everything needed for the dashboard.
    depth="quick" analyzes at most 200 comments spread across 5 videos.
    depth="deep" analyzes up to 1000 comments across 10 videos.
    """
    channel = resolve_channel(api_key, query)

    # If contentDetails was somehow not returned, re-fetch once
    if "contentDetails" not in channel:
        yt = _build_client(api_key)
        resp = yt.channels().list(
            part="snippet,statistics,brandingSettings,topicDetails,contentDetails",
            id=channel["id"],
        ).execute()
        if resp.get("items"):
            channel = resp["items"][0]

    uploads_id = channel.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
    if not uploads_id:
        raise ValueError(f"Could not locate uploads playlist for channel {channel.get('id', '')}")

    # Videos to fetch
    n_videos = 10 if depth == "deep" else 5
    per_video_comments = 100 if depth == "deep" else 40  # 5 * 40 = 200 max for quick

    playlist_items = fetch_uploads(api_key, uploads_id, max_results=n_videos * 2)
    video_ids = [
        item["contentDetails"]["videoId"]
        for item in playlist_items
        if "contentDetails" in item
    ][:n_videos * 2]  # over-fetch, trim after video details

    video_details = fetch_video_details(api_key, video_ids)
    # Sort newest first
    video_details.sort(
        key=lambda v: v["snippet"].get("publishedAt", ""), reverse=True
    )
    top_videos = video_details[:n_videos]

    raw_comments = fetch_comments(
        api_key,
        [v["id"] for v in top_videos],
        per_video=per_video_comments,
    )

    max_total_comments = 1000 if depth == "deep" else 200
    comments = raw_comments[:max_total_comments]

    return {
        "channel": channel,
        "videos": video_details,
        "top_videos": top_videos,
        "comments": comments,
    }
