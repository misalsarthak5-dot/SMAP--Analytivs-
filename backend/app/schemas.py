"""Pydantic models for API request / response shapes."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


# ── Channel ──────────────────────────────────────────────────────────────────

class ChannelInfo(BaseModel):
    id: str
    name: str
    handle: str
    description: str
    avatar_url: str
    banner_url: str
    country: str
    published_at: str
    category: str
    subscribers: int
    total_views: int
    video_count: int
    keywords: List[str]


class ChannelSearchResult(BaseModel):
    channel_id: str
    title: str
    handle: str
    avatar: str
    subscribers: int



# ── KPIs ─────────────────────────────────────────────────────────────────────

class KPIValue(BaseModel):
    value: float
    delta: Optional[float] = None
    delta_pct: Optional[float] = None


class CatalogScale(BaseModel):
    value: int
    cadence: str


class KPIs(BaseModel):
    subscribers: KPIValue
    total_views: KPIValue
    catalog_scale: CatalogScale
    engagement_rate: KPIValue
    analyzed_nodes: KPIValue
    avg_views_per_upload: KPIValue


# ── Audience Trajectory ──────────────────────────────────────────────────────

class TrajectoryPoint(BaseModel):
    date: str
    views: Optional[float] = None
    forecast: Optional[float] = None


# ── Release Velocity ─────────────────────────────────────────────────────────

class ReleaseVelocityItem(BaseModel):
    number: int
    title: str
    views: int
    views_per_day: float
    vs_avg_pct: float


# ── Top Videos ───────────────────────────────────────────────────────────────

class TopVideo(BaseModel):
    title: str
    views: int
    likes: int
    comments: int
    thumbnail: str
    published_at: str


# ── Sentiment ────────────────────────────────────────────────────────────────

class SentimentBreakdown(BaseModel):
    positive: float
    neutral: float
    negative: float
    total_analyzed: int


# ── Emotions ─────────────────────────────────────────────────────────────────

class EmotionBreakdown(BaseModel):
    joy: float
    curiosity: float
    neutral: float
    skepticism: float
    frustration: float
    sadness: float
    fear: float


# ── Topics ───────────────────────────────────────────────────────────────────

class TopicTag(BaseModel):
    tag: str
    count: int


# ── High-repetition inquiry ──────────────────────────────────────────────────

class HighRepetitionInquiry(BaseModel):
    question: str
    count: int
    suggested_reply: str


# ── Comments ─────────────────────────────────────────────────────────────────

class CommentItem(BaseModel):
    author: str
    handle: str
    text: str
    intent: str
    sentiment: str
    published_at: str
    avatar_initials: str


# ── Geography ────────────────────────────────────────────────────────────────

class GeoRegion(BaseModel):
    region: str
    pct: float


class Geography(BaseModel):
    estimated: bool = True
    distribution: List[GeoRegion] = []
    peak_window: str = "—"
    geo_available: Optional[bool] = True


# ── Alerts ───────────────────────────────────────────────────────────────────

class AlertItem(BaseModel):
    type: str
    message: str


# ── Dashboard & Analysis Responses ──────────────────────────────────────────

class AnalysisResponse(BaseModel):
    sentiment: SentimentBreakdown
    emotions: EmotionBreakdown
    topics: List[TopicTag]
    high_repetition_inquiry: Optional[HighRepetitionInquiry] = None
    comments: List[CommentItem]
    analyzed_nodes: int
    alerts: List[AlertItem] = []
    analysis_basis: Optional[str] = None


class DashboardResponse(BaseModel):
    source: str
    is_mock: bool
    fetched_at: str
    channel: ChannelInfo
    kpis: KPIs
    audience_trajectory: List[TrajectoryPoint]
    release_velocity: List[ReleaseVelocityItem]
    top_videos: List[TopVideo]
    sentiment: Optional[SentimentBreakdown] = None
    emotions: Optional[EmotionBreakdown] = None
    topics: List[TopicTag] = []
    high_repetition_inquiry: Optional[HighRepetitionInquiry] = None
    comments: List[CommentItem] = []
    geography: Optional[Geography] = None
    alerts: List[AlertItem] = []
    analysis_basis: Optional[str] = None
    analysis_pending: Optional[bool] = False

