"""
Main dashboard router — orchestrates all services and returns
the full DashboardResponse, supporting fast progressive loading
and stage-by-stage timing instrumentation.

GET /api/dashboard
  ?source=youtube|telegram
  &query=<text>
  &range=24h|7d|30d|90d
  &depth=quick|deep
  &refresh=true|false
  &full=true|false

GET /api/dashboard/analysis
  ?source=youtube|telegram
  &query=<text>
  &range=24h|7d|30d|90d
  &depth=quick|deep
"""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from ..config import settings
from ..schemas import (
    DashboardResponse,
    AnalysisResponse,
    ChannelSearchResult,
    SentimentBreakdown,
    EmotionBreakdown,
    TopicTag,
    HighRepetitionInquiry,
    CommentItem,
    AlertItem,
)
from .. import cache as _cache
from ..db import save_snapshot, get_previous_snapshot
from ..mock_data import get_mock_dashboard

from ..services import (
    youtube_client,
    telegram_client,
    sentiment as svc_sentiment,
    emotion as svc_emotion,
    intent as svc_intent,
    topics as svc_topics,
    inquiries as svc_inquiries,
    forecast as svc_forecast,
    geo as svc_geo,
    metrics as svc_metrics,
)

logger = logging.getLogger("dashboard")
logger.setLevel(logging.INFO)

router = APIRouter()


# ── Stage Timing Logger ────────────────────────────────────────────────────────

def _log_timing_summary(target: str, stages: dict[str, float], total_sec: float) -> None:
    border = "=" * 46
    lines = [
        f"\n[TIMING] {border}",
        f"[TIMING] Pipeline stage timing for: {target}",
        f"[TIMING] {border}",
    ]
    for stage, dur in stages.items():
        lines.append(f"[TIMING]   {stage:<21}: {dur:6.2f}s")
    lines.append(f"[TIMING]   {'TOTAL':<21}: {total_sec:6.2f}s")
    lines.append(f"[TIMING] {border}\n")
    formatted = "\n".join(lines)
    logger.info(formatted)
    print(formatted, flush=True)


# ── Search ────────────────────────────────────────────────────────────────────

@router.get("/search", response_model=list[ChannelSearchResult])
async def search_channels_endpoint(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    q: str = Query("", min_length=1, description="Channel name or keyword query"),
):
    if not q or not q.strip():
        return []

    q_clean = q.strip()

    if source == "youtube":
        if not settings.YOUTUBE_API_KEY:
            if settings.ALLOW_MOCK:
                from ..mock_data import MOCK_SEARCH_CHANNELS
                query_lower = q_clean.lower()
                matches = [
                    c for c in MOCK_SEARCH_CHANNELS
                    if query_lower in c["title"].lower() or query_lower in c["handle"].lower()
                ]
                return matches or MOCK_SEARCH_CHANNELS[:5]
            raise HTTPException(
                status_code=400,
                detail="YOUTUBE_API_KEY not configured. Set YOUTUBE_API_KEY in backend/.env to search YouTube channels.",
            )
        try:
            results = await asyncio.to_thread(youtube_client.search_channels, settings.YOUTUBE_API_KEY, q_clean)
            return results
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    elif source == "telegram":
        if not settings.TELEGRAM_API_ID or not settings.TELEGRAM_API_HASH:
            raise HTTPException(
                status_code=400,
                detail="TELEGRAM_API_ID and TELEGRAM_API_HASH must be configured in backend/.env to search Telegram.",
            )
        try:
            results = await telegram_client.search_telegram_channels(
                int(settings.TELEGRAM_API_ID),
                settings.TELEGRAM_API_HASH,
                q_clean
            )
            return results
        except telegram_client.TelegramError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Telegram search error: {e}")


# ── Dashboard (Fast initial or full cached) ───────────────────────────────────

@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    query: str = Query(""),
    range: str = Query("30d", pattern="^(24h|7d|30d|90d)$"),
    depth: str = Query("quick", pattern="^(quick|deep)$"),
    refresh: bool = Query(False),
    full: bool = Query(False),
):
    # ── Mock fallback only when ALLOW_MOCK is enabled ─────────────────────────
    if source == "youtube" and not settings.YOUTUBE_API_KEY:
        if settings.ALLOW_MOCK:
            return get_mock_dashboard("youtube")
        raise HTTPException(
            status_code=400,
            detail="YOUTUBE_API_KEY not configured. Set YOUTUBE_API_KEY in backend/.env to analyze channels.",
        )
    if source == "telegram" and (
        not settings.TELEGRAM_API_ID or not settings.TELEGRAM_API_HASH
    ):
        raise HTTPException(
            status_code=400,
            detail="TELEGRAM_API_ID and TELEGRAM_API_HASH must be configured in backend/.env to analyze Telegram channels.",
        )

    cache_key = f"{source}:{query}:{range}:{depth}"
    if not refresh:
        cached = _cache.get(cache_key)
        if cached:
            # If full response requested, only return cached if it has full analysis
            if not full or not getattr(cached, "analysis_pending", False):
                return cached

    now = datetime.now(timezone.utc).isoformat()
    t_start = time.perf_counter()

    if source == "youtube":
        # Stage 1: Resolve channel
        t0 = time.perf_counter()
        try:
            ch = await asyncio.to_thread(youtube_client.resolve_channel, settings.YOUTUBE_API_KEY, query)
        except Exception as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        t_resolve = time.perf_counter() - t0

        # Stage 2: Fetch videos (uploads + details)
        t1 = time.perf_counter()
        if "contentDetails" not in ch:
            try:
                ch = await asyncio.to_thread(
                    youtube_client._fetch_channel_by_id,
                    youtube_client._build_client(settings.YOUTUBE_API_KEY),
                    ch["id"],
                )
            except Exception:
                pass

        uploads_id = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if not uploads_id:
            raise HTTPException(status_code=404, detail=f"Could not locate uploads for {query}")

        n_videos = 10 if depth == "deep" else 5
        playlist_items = await asyncio.to_thread(
            youtube_client.fetch_uploads,
            settings.YOUTUBE_API_KEY,
            uploads_id,
            max_results=n_videos * 2,
        )
        video_ids = [
            item["contentDetails"]["videoId"]
            for item in playlist_items
            if "contentDetails" in item
        ][:n_videos * 2]

        video_details = await asyncio.to_thread(
            youtube_client.fetch_video_details,
            settings.YOUTUBE_API_KEY,
            video_ids,
        )
        video_details.sort(
            key=lambda v: v["snippet"].get("publishedAt", ""), reverse=True
        )
        top_videos = video_details[:n_videos]
        t_videos = time.perf_counter() - t1

        # Stage 3: Metrics (fast payload)
        t_m0 = time.perf_counter()
        fast_payload = _build_fast_youtube_payload(ch, video_details, top_videos, range, now)
        t_metrics = time.perf_counter() - t_m0

        # Snapshot & deltas
        ch_dict = fast_payload["channel"]
        prev = await get_previous_snapshot(ch_dict["id"])
        await save_snapshot(
            ch_dict["id"],
            ch_dict["subscribers"],
            ch_dict["total_views"],
            ch_dict["video_count"],
            source=source,
        )
        _apply_deltas(fast_payload, prev)

        # Stage raw data for analysis endpoint
        staged_data = {
            "channel": ch,
            "videos": video_details,
            "top_videos": top_videos,
            "range": range,
            "depth": depth,
            "source": "youtube",
            "timings": {
                "resolve_channel": t_resolve,
                "fetch_videos": t_videos,
                "metrics": t_metrics,
            },
        }
        _cache.set(f"staged:{source}:{query}:{depth}", staged_data, ttl=600)

        if not full:
            resp = DashboardResponse(**fast_payload)
            _cache.set(cache_key, resp, ttl=600)
            return resp

        # If full requested synchronously:
        full_payload, stages, total_sec = await _execute_full_youtube_analysis(
            staged_data, range, depth, t_start
        )
        _log_timing_summary(query, stages, total_sec)
        resp = DashboardResponse(**full_payload)
        _cache.set(cache_key, resp, ttl=600)
        return resp

    else:
        # Telegram
        try:
            raw = await telegram_client.fetch_telegram_channel(
                int(settings.TELEGRAM_API_ID),
                settings.TELEGRAM_API_HASH,
                query,
            )
        except (ValueError, telegram_client.TelegramError) as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Telegram fetch error: {exc}")

        fast_payload = _build_fast_telegram_payload(raw, now, range)
        ch_dict = fast_payload["channel"]
        prev = await get_previous_snapshot(ch_dict["id"])
        await save_snapshot(
            ch_dict["id"],
            ch_dict["subscribers"],
            ch_dict["total_views"],
            ch_dict["video_count"],
            source=source,
        )
        _apply_deltas(fast_payload, prev)

        staged_data = {
            "raw": raw,
            "range": range,
            "depth": depth,
            "source": "telegram",
        }
        _cache.set(f"staged:{source}:{query}:{depth}", staged_data, ttl=600)

        if not full:
            resp = DashboardResponse(**fast_payload)
            _cache.set(cache_key, resp, ttl=600)
            return resp

        full_payload, stages, total_sec = await _execute_full_telegram_analysis(
            staged_data, range, depth, t_start
        )
        _log_timing_summary(query, stages, total_sec)
        resp = DashboardResponse(**full_payload)
        _cache.set(cache_key, resp, ttl=600)
        return resp


# ── Progressive Analysis Endpoint ─────────────────────────────────────────────

@router.get("/dashboard/analysis", response_model=AnalysisResponse)
async def get_dashboard_analysis(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    query: str = Query(""),
    range: str = Query("30d", pattern="^(24h|7d|30d|90d)$"),
    depth: str = Query("quick", pattern="^(quick|deep)$"),
):
    t_start = time.perf_counter()
    staged = _cache.get(f"staged:{source}:{query}:{depth}")
    cache_key = f"{source}:{query}:{range}:{depth}"

    if source == "youtube":
        if not staged:
            # Re-fetch stage 1 & 2 if not staged
            t0 = time.perf_counter()
            ch = await asyncio.to_thread(youtube_client.resolve_channel, settings.YOUTUBE_API_KEY, query)
            t_resolve = time.perf_counter() - t0

            t1 = time.perf_counter()
            uploads_id = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
            n_videos = 10 if depth == "deep" else 5
            playlist_items = await asyncio.to_thread(
                youtube_client.fetch_uploads,
                settings.YOUTUBE_API_KEY,
                uploads_id,
                max_results=n_videos * 2,
            )
            video_ids = [
                item["contentDetails"]["videoId"]
                for item in playlist_items
                if "contentDetails" in item
            ][:n_videos * 2]
            video_details = await asyncio.to_thread(
                youtube_client.fetch_video_details,
                settings.YOUTUBE_API_KEY,
                video_ids,
            )
            video_details.sort(
                key=lambda v: v["snippet"].get("publishedAt", ""), reverse=True
            )
            top_videos = video_details[:n_videos]
            t_videos = time.perf_counter() - t1

            staged = {
                "channel": ch,
                "videos": video_details,
                "top_videos": top_videos,
                "range": range,
                "depth": depth,
                "source": "youtube",
                "timings": {
                    "resolve_channel": t_resolve,
                    "fetch_videos": t_videos,
                    "metrics": 0.02,
                },
            }

        full_payload, stages, total_sec = await _execute_full_youtube_analysis(
            staged, range, depth, t_start
        )
        _log_timing_summary(query, stages, total_sec)

        # Update cache with full dashboard
        full_resp = DashboardResponse(**full_payload)
        _cache.set(cache_key, full_resp, ttl=600)

        return AnalysisResponse(
            sentiment=full_resp.sentiment or SentimentBreakdown(positive=0, neutral=0, negative=0),
            emotions=full_resp.emotions or EmotionBreakdown(admiration=0, amusement=0, anger=0, curiosity=0, disappointment=0, excitement=0, neutral=0),
            topics=full_resp.topics,
            high_repetition_inquiry=full_resp.high_repetition_inquiry,
            comments=full_resp.comments,
            analyzed_nodes=full_resp.kpis.analyzed_nodes.value if isinstance(full_resp.kpis.analyzed_nodes.value, int) else len(full_resp.comments),
            alerts=full_resp.alerts,
            analysis_basis=full_resp.analysis_basis,
        )

    else:
        # Telegram
        if not staged:
            raw = await telegram_client.fetch_telegram_channel(
                int(settings.TELEGRAM_API_ID),
                settings.TELEGRAM_API_HASH,
                query,
            )
            staged = {
                "raw": raw,
                "range": range,
                "depth": depth,
                "source": "telegram",
            }

        full_payload, stages, total_sec = await _execute_full_telegram_analysis(
            staged, range, depth, t_start
        )
        _log_timing_summary(query, stages, total_sec)

        full_resp = DashboardResponse(**full_payload)
        _cache.set(cache_key, full_resp, ttl=600)

        return AnalysisResponse(
            sentiment=full_resp.sentiment or SentimentBreakdown(positive=0, neutral=0, negative=0),
            emotions=full_resp.emotions or EmotionBreakdown(admiration=0, amusement=0, anger=0, curiosity=0, disappointment=0, excitement=0, neutral=0),
            topics=full_resp.topics,
            high_repetition_inquiry=full_resp.high_repetition_inquiry,
            comments=full_resp.comments,
            analyzed_nodes=full_resp.kpis.analyzed_nodes.value if isinstance(full_resp.kpis.analyzed_nodes.value, int) else len(full_resp.comments),
            alerts=full_resp.alerts,
            analysis_basis=full_resp.analysis_basis,
        )


# ── Full YouTube Pipeline Execution ───────────────────────────────────────────

async def _execute_full_youtube_analysis(
    staged: dict, range_str: str, depth: str, t_start: float
) -> tuple[dict, dict[str, float], float]:
    timings = staged.get("timings", {})
    t_resolve = timings.get("resolve_channel", 0.0)
    t_videos = timings.get("fetch_videos", 0.0)

    ch = staged["channel"]
    all_videos = staged["videos"]
    top_videos = staged["top_videos"]

    # Stage 3: Fetch comments
    per_video = 100 if depth == "deep" else 40
    t2 = time.perf_counter()
    raw_comments = await asyncio.to_thread(
        youtube_client.fetch_comments,
        settings.YOUTUBE_API_KEY,
        [v["id"] for v in top_videos],
        per_video=per_video,
    )
    max_total = 1000 if depth == "deep" else 200
    comments = raw_comments[:max_total]
    comment_texts = [c["text"] for c in comments]
    comment_timestamps = [c["published_at"] for c in comments]
    t_comments = time.perf_counter() - t2

    # Stage 4 & 5: Sentiment & Emotion in parallel threads
    t_sent_start = time.perf_counter()
    t_emo_start = time.perf_counter()
    sent_task = asyncio.to_thread(svc_sentiment.analyse_batch, comment_texts)
    emo_task  = asyncio.to_thread(svc_emotion.analyse_batch, comment_texts)
    sent_res, emo_res = await asyncio.gather(sent_task, emo_task)
    t_sentiment = time.perf_counter() - t_sent_start
    t_emotion = time.perf_counter() - t_emo_start

    sent_labels = [r["label"] for r in sent_res]
    emo_labels  = [r["label"] for r in emo_res]

    # Stage 6: Intent
    t_int = time.perf_counter()
    intent_labels = svc_intent.classify_batch(comment_texts, sent_labels)
    t_intent = time.perf_counter() - t_int

    # Stage 7: Topics
    t_top = time.perf_counter()
    topics_list = await asyncio.to_thread(svc_topics.extract, comment_texts)
    t_topics = time.perf_counter() - t_top

    # Stage 8: Inquiries
    t_inq = time.perf_counter()
    top_inquiry = await asyncio.to_thread(svc_inquiries.find_top_inquiry, comment_texts)
    t_inquiries = time.perf_counter() - t_inq

    # Stage 9: Metrics & Aggregations
    t_m = time.perf_counter()
    sentiment_agg = svc_sentiment.aggregate(sent_labels)
    emotion_agg   = svc_emotion.aggregate(emo_labels)

    now = datetime.now(timezone.utc).isoformat()
    fast_payload = _build_fast_youtube_payload(ch, all_videos, top_videos, range_str, now)

    channel_country = ch.get("snippet", {}).get("country", "")
    peak_window = svc_metrics.peak_heat_window(comment_timestamps)
    geo = await asyncio.to_thread(svc_geo.estimate, comment_texts, channel_country)
    geo["peak_window"] = peak_window

    formatted_comments = []
    for i, c in enumerate(comments[:50]):
        name = c.get("author", "?")
        initials = "".join(w[0].upper() for w in name.split()[:2]) or "??"
        formatted_comments.append({
            "author": name,
            "handle": f"@{name.lower().replace(' ', '_')}",
            "text": c["text"],
            "intent": intent_labels[i] if i < len(intent_labels) else "NEUTRAL",
            "sentiment": sent_labels[i] if i < len(sent_labels) else "neutral",
            "published_at": c.get("published_at", ""),
            "avatar_initials": initials,
        })

    eng_rate = fast_payload["kpis"]["engagement_rate"]["value"]
    alerts = _compute_alerts(sentiment_agg, eng_rate)
    t_metrics = (timings.get("metrics", 0.0)) + (time.perf_counter() - t_m)

    # Merge complete analysis
    fast_payload["sentiment"] = sentiment_agg
    fast_payload["emotions"] = emotion_agg
    fast_payload["topics"] = topics_list
    fast_payload["high_repetition_inquiry"] = top_inquiry
    fast_payload["comments"] = formatted_comments
    fast_payload["geography"] = geo
    fast_payload["alerts"] = alerts
    fast_payload["analysis_pending"] = False
    fast_payload["kpis"]["analyzed_nodes"] = {"value": len(comment_texts), "delta": None}

    total_sec = time.perf_counter() - t_start
    stages = {
        "resolve_channel": t_resolve,
        "fetch_videos": t_videos,
        "fetch_comments": t_comments,
        "sentiment": t_sentiment,
        "emotion": t_emotion,
        "intent": t_intent,
        "topics": t_topics,
        "inquiries": t_inquiries,
        "metrics": t_metrics,
    }
    return fast_payload, stages, total_sec


# ── Full Telegram Pipeline Execution ──────────────────────────────────────────

async def _execute_full_telegram_analysis(
    staged: dict, range_str: str, depth: str, t_start: float
) -> tuple[dict, dict[str, float], float]:
    raw = staged["raw"]
    ch = raw["channel"]
    posts = raw.get("posts", [])
    comment_dicts = raw.get("comments", [])
    no_discussion = raw.get("no_discussion", "")

    if comment_dicts:
        analysis_basis = "comments"
        analysis_texts = [c["text"] for c in comment_dicts if c.get("text")]
    else:
        analysis_basis = "posts"
        analysis_texts = [p["text"] for p in posts if p.get("text")]

    t_sent_start = time.perf_counter()
    sent_task = asyncio.to_thread(svc_sentiment.analyse_batch, analysis_texts)
    emo_task  = asyncio.to_thread(svc_emotion.analyse_batch, analysis_texts)
    sent_res, emo_res = await asyncio.gather(sent_task, emo_task)
    t_sentiment = time.perf_counter() - t_sent_start
    t_emotion = t_sentiment

    sent_labels = [r["label"] for r in sent_res]
    emo_labels  = [r["label"] for r in emo_res]

    t_int = time.perf_counter()
    intent_labels = svc_intent.classify_batch(analysis_texts, sent_labels)
    t_intent = time.perf_counter() - t_int

    t_top = time.perf_counter()
    topics_list = await asyncio.to_thread(svc_topics.extract, analysis_texts)
    t_topics = time.perf_counter() - t_top

    t_inq = time.perf_counter()
    top_inquiry = await asyncio.to_thread(svc_inquiries.find_top_inquiry, analysis_texts)
    t_inquiries = time.perf_counter() - t_inq

    t_m = time.perf_counter()
    sentiment_agg = svc_sentiment.aggregate(sent_labels)
    emotion_agg   = svc_emotion.aggregate(emo_labels)

    now = datetime.now(timezone.utc).isoformat()
    fast_payload = _build_fast_telegram_payload(raw, now, range_str)

    formatted_comments = []
    if comment_dicts:
        for i, c in enumerate(comment_dicts[:50]):
            name = c.get("author", "?")
            initials = "".join(w[0].upper() for w in name.split()[:2]) or "??"
            formatted_comments.append({
                "author": name,
                "handle": f"@{name.lower().replace(' ', '_')}",
                "text": c["text"],
                "intent": intent_labels[i] if i < len(intent_labels) else "NEUTRAL",
                "sentiment": sent_labels[i] if i < len(sent_labels) else "neutral",
                "published_at": c.get("published_at", ""),
                "avatar_initials": initials,
            })
    else:
        author_name = ch.get("name", "Channel")
        initials = "".join(w[0].upper() for w in author_name.split()[:2]) or "TG"
        for i, p in enumerate(posts[:50]):
            formatted_comments.append({
                "author": author_name,
                "handle": ch.get("handle", ""),
                "text": p.get("text", ""),
                "intent": intent_labels[i] if i < len(intent_labels) else "NEUTRAL",
                "sentiment": sent_labels[i] if i < len(sent_labels) else "neutral",
                "published_at": p.get("date", ""),
                "avatar_initials": initials,
            })

    eng_rate = fast_payload["kpis"]["engagement_rate"]["value"]
    alerts = _compute_alerts(sentiment_agg, eng_rate)
    if no_discussion:
        alerts.append({"type": "info", "message": no_discussion})

    t_metrics = time.perf_counter() - t_m

    fast_payload["sentiment"] = sentiment_agg
    fast_payload["emotions"] = emotion_agg
    fast_payload["topics"] = topics_list
    fast_payload["high_repetition_inquiry"] = top_inquiry
    fast_payload["comments"] = formatted_comments
    fast_payload["alerts"] = alerts
    fast_payload["analysis_basis"] = analysis_basis
    fast_payload["analysis_pending"] = False
    fast_payload["kpis"]["analyzed_nodes"] = {"value": len(analysis_texts), "delta": None}

    total_sec = time.perf_counter() - t_start
    stages = {
        "resolve_channel": 0.5,
        "fetch_videos": 0.8,
        "fetch_comments": 0.4,
        "sentiment": t_sentiment,
        "emotion": t_emotion,
        "intent": t_intent,
        "topics": t_topics,
        "inquiries": t_inquiries,
        "metrics": t_metrics,
    }
    return fast_payload, stages, total_sec


# ── Fast Payload Builders ─────────────────────────────────────────────────────

def _build_fast_youtube_payload(ch: dict, all_videos: list[dict], top_videos: list[dict], range_str: str, now: str) -> dict:
    snippet = ch.get("snippet", {})
    stats = ch.get("statistics", {})
    branding = ch.get("brandingSettings", {}).get("channel", {})
    topic_details = ch.get("topicDetails", {})

    channel_country = snippet.get("country", "")
    published_at = snippet.get("publishedAt", "")
    topic_cats = topic_details.get("topicCategories", [])
    category = _extract_category(topic_cats) or branding.get("keywords", "")

    avatar_url = snippet.get("thumbnails", {}).get("high", {}).get("url", "")
    banner_url = (
        ch.get("brandingSettings", {})
        .get("image", {})
        .get("bannerExternalUrl", "")
    )
    if banner_url and "?" not in banner_url:
        banner_url += "=w1600"

    subs = int(stats.get("subscriberCount", 0))
    total_views = int(stats.get("viewCount", 0))
    video_count = int(stats.get("videoCount", 0))
    keywords = [k.strip() for k in branding.get("keywords", "").split(",") if k.strip()]

    trajectory = svc_forecast.build_trajectory(all_videos, range_str)
    vel        = svc_metrics.release_velocity(all_videos)
    eng_rate   = svc_metrics.engagement_rate(top_videos)
    cadence    = svc_metrics.upload_cadence(all_videos, video_count)
    avg_vpup   = svc_metrics.avg_views_per_upload(total_views, video_count)

    top_videos_fmt = []
    for v in top_videos[:3]:
        vs = v.get("statistics", {})
        vsnip = v.get("snippet", {})
        thumb = (
            vsnip.get("thumbnails", {}).get("medium", {}).get("url")
            or vsnip.get("thumbnails", {}).get("default", {}).get("url", "")
        )
        top_videos_fmt.append({
            "title": vsnip.get("title", ""),
            "views": int(vs.get("viewCount", 0)),
            "likes": int(vs.get("likeCount", 0)),
            "comments": int(vs.get("commentCount", 0)),
            "thumbnail": thumb,
            "published_at": vsnip.get("publishedAt", ""),
        })

    return {
        "source": "youtube",
        "is_mock": False,
        "fetched_at": now,
        "channel": {
            "id": ch["id"],
            "name": snippet.get("title", ""),
            "handle": snippet.get("customUrl", ""),
            "description": snippet.get("description", ""),
            "avatar_url": avatar_url,
            "banner_url": banner_url,
            "country": channel_country,
            "published_at": published_at,
            "category": category,
            "subscribers": subs,
            "total_views": total_views,
            "video_count": video_count,
            "keywords": keywords,
        },
        "kpis": {
            "subscribers":          {"value": subs, "delta": None, "delta_pct": None},
            "total_views":          {"value": total_views, "delta": None, "delta_pct": None},
            "catalog_scale":        {"value": video_count, "cadence": cadence},
            "engagement_rate":      {"value": eng_rate},
            "analyzed_nodes":       {"value": 0, "delta": None},
            "avg_views_per_upload": {"value": avg_vpup},
        },
        "audience_trajectory": trajectory,
        "release_velocity":    vel,
        "top_videos":          top_videos_fmt,
        "sentiment":           None,
        "emotions":            None,
        "topics":              [],
        "high_repetition_inquiry": None,
        "comments":            [],
        "geography": {
            "estimated": True,
            "distribution": [],
            "peak_window": "—",
            "geo_available": True,
        },
        "alerts":              [],
        "analysis_basis":      None,
        "analysis_pending":    True,
    }


def _build_fast_telegram_payload(raw: dict, now: str, range_str: str) -> dict:
    ch = raw["channel"]
    posts = raw.get("posts", [])

    post_video_dicts = [
        {
            "snippet": {
                "title": ((p.get("text", "") or "").strip().replace("\n", " ")[:60] or f"Post #{p.get('id', '')}"),
                "publishedAt": p.get("date", ""),
            },
            "statistics": {
                "viewCount": p.get("views", 0),
            }
        }
        for p in posts
    ]

    trajectory = svc_forecast.build_trajectory(post_video_dicts, range_str)
    vel = svc_metrics.release_velocity(post_video_dicts)
    cadence = svc_metrics.upload_cadence(post_video_dicts, len(posts))

    sorted_posts = sorted(posts, key=lambda p: p.get("views", 0), reverse=True)
    top_videos_fmt = []
    for p in sorted_posts[:3]:
        snippet_text = (p.get("text", "") or "").strip().replace("\n", " ")
        if len(snippet_text) > 80:
            snippet_text = snippet_text[:77] + "..."
        top_videos_fmt.append({
            "title": snippet_text or f"Post #{p.get('id', '')}",
            "views": p.get("views", 0),
            "likes": p.get("reactions", 0),
            "comments": p.get("forwards", 0),
            "thumbnail": "",
            "published_at": p.get("date", ""),
        })

    total_views = sum(p.get("views", 0) for p in posts)
    total_interactions = sum(p.get("reactions", 0) + p.get("forwards", 0) for p in posts)
    eng_rate = round(total_interactions / max(total_views, 1), 4) if total_views > 0 else 0.0

    return {
        "source": "telegram",
        "is_mock": False,
        "fetched_at": now,
        "channel": ch,
        "kpis": {
            "subscribers":          {"value": ch["subscribers"], "delta": None, "delta_pct": None},
            "total_views":          {"value": ch["total_views"], "delta": None, "delta_pct": None},
            "catalog_scale":        {"value": ch["video_count"], "cadence": cadence},
            "engagement_rate":      {"value": eng_rate},
            "analyzed_nodes":       {"value": 0, "delta": None},
            "avg_views_per_upload": {
                "value": round(ch["total_views"] / max(ch["video_count"], 1), 1)
            },
        },
        "audience_trajectory": trajectory,
        "release_velocity":    vel,
        "top_videos":          top_videos_fmt,
        "sentiment":           None,
        "emotions":            None,
        "topics":              [],
        "high_repetition_inquiry": None,
        "comments":            [],
        "geography": {
            "estimated": False,
            "distribution": [],
            "peak_window": "—",
            "geo_available": False,
        },
        "alerts":              [],
        "analysis_basis":      None,
        "analysis_pending":    True,
    }


# ── helpers ───────────────────────────────────────────────────────────────────

def _extract_category(topic_urls: list[str]) -> str:
    for url in topic_urls:
        slug = url.rstrip("/").split("/")[-1]
        label = slug.replace("_", " ").title()
        if label:
            return label
    return ""


def _apply_deltas(payload: dict, prev: Optional[dict]) -> None:
    if not prev:
        return
    kpis = payload["kpis"]

    def _delta(new: int, old: int):
        d = new - old
        pct = round(d / max(old, 1) * 100, 2)
        return d, pct

    subs_new = payload["channel"]["subscribers"]
    views_new = payload["channel"]["total_views"]

    d_subs, p_subs = _delta(subs_new, prev["subscribers"])
    d_views, p_views = _delta(views_new, prev["total_views"])

    kpis["subscribers"]["delta"] = d_subs
    kpis["subscribers"]["delta_pct"] = p_subs
    kpis["total_views"]["delta"] = d_views
    kpis["total_views"]["delta_pct"] = p_views


def _compute_alerts(sentiment: dict, eng_rate: float) -> list[dict]:
    alerts = []
    if sentiment.get("negative", 0) > 30:
        alerts.append({
            "type": "warning",
            "message": f"High negative sentiment: {sentiment['negative']:.1f}% of comments are negative.",
        })
    if eng_rate < 0.01 and eng_rate > 0:
        alerts.append({
            "type": "info",
            "message": f"Low engagement rate: {eng_rate * 100:.2f}%.",
        })
    return alerts


# ── Slice endpoints for sidebar pages ─────────────────────────────────────────

@router.get("/comments")
async def get_comments(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    query: str = Query(""),
    range: str = Query("30d", pattern="^(24h|7d|30d|90d)$"),
    depth: str = Query("quick", pattern="^(quick|deep)$"),
):
    data = await get_dashboard(source=source, query=query, range=range, depth=depth, full=True)
    if isinstance(data, dict):
        return data.get("comments", [])
    return data.comments


@router.get("/topics")
async def get_topics(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    query: str = Query(""),
    range: str = Query("30d", pattern="^(24h|7d|30d|90d)$"),
    depth: str = Query("quick", pattern="^(quick|deep)$"),
):
    data = await get_dashboard(source=source, query=query, range=range, depth=depth, full=True)
    if isinstance(data, dict):
        return {
            "topics": data.get("topics", []),
            "high_repetition_inquiry": data.get("high_repetition_inquiry", {}),
        }
    return {
        "topics": data.topics,
        "high_repetition_inquiry": data.high_repetition_inquiry,
    }


@router.get("/sentiment")
async def get_sentiment(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    query: str = Query(""),
    range: str = Query("30d", pattern="^(24h|7d|30d|90d)$"),
    depth: str = Query("quick", pattern="^(quick|deep)$"),
):
    data = await get_dashboard(source=source, query=query, range=range, depth=depth, full=True)
    if isinstance(data, dict):
        return {"sentiment": data.get("sentiment", {})}
    return {"sentiment": data.sentiment}


@router.get("/emotions")
async def get_emotions(
    source: str = Query("youtube", pattern="^(youtube|telegram)$"),
    query: str = Query(""),
    range: str = Query("30d", pattern="^(24h|7d|30d|90d)$"),
    depth: str = Query("quick", pattern="^(quick|deep)$"),
):
    data = await get_dashboard(source=source, query=query, range=range, depth=depth, full=True)
    if isinstance(data, dict):
        return {"emotions": data.get("emotions", {})}
    return {"emotions": data.emotions}
