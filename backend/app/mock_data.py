"""
Mock dashboard payload.

Returned when no API key is configured (is_mock=True).
Mirrors the data the original hardcoded UI was showing.
"""

from __future__ import annotations

from datetime import datetime, timezone

MOCK_SEARCH_CHANNELS = [
    {
        "channel_id": "UCX6OQ3DkcsbYNE6H8uQQuVA",
        "title": "MrBeast",
        "handle": "@MrBeast",
        "avatar": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop",
        "subscribers": 315000000,
    },
    {
        "channel_id": "UCBJycsmduvYEL83R_U4JriQ",
        "title": "Marques Brownlee",
        "handle": "@mkbhd",
        "avatar": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop",
        "subscribers": 19200000,
    },
    {
        "channel_id": "UCHnyfMqiRRG1u-2MsSQLbXA",
        "title": "Veritasium",
        "handle": "@veritasium",
        "avatar": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop",
        "subscribers": 16100000,
    },
    {
        "channel_id": "UCsTcErHg8oDvUnTzoqsYeNw",
        "title": "Unbox Therapy",
        "handle": "@unboxtherapy",
        "avatar": "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?w=100&h=100&fit=crop",
        "subscribers": 24300000,
    },
    {
        "channel_id": "UCV6KDgJskWaEckne5aPA0aQ",
        "title": "Graham Stephan",
        "handle": "@GrahamStephan",
        "avatar": "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=100&h=100&fit=crop",
        "subscribers": 4600000,
    },
]


def get_mock_dashboard(source: str = "youtube") -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "source": source,
        "is_mock": True,
        "fetched_at": now,
        "channel": {
            "id": "UCmock000000000000000001",
            "name": "Alex Vance | FutureTech Lab",
            "handle": "@futuretechlab",
            "description": (
                "Deconstructing breakthroughs in artificial intelligence, "
                "quantum computing and robotics through multi-modal telemetry "
                "and empirical testing pipelines."
            ),
            "avatar_url": (
                "https://images.unsplash.com/photo-1500648767791-00dcc994a43e"
                "?w=300&h=300&fit=crop"
            ),
            "banner_url": (
                "https://images.unsplash.com/photo-1518770660439-4636190af475"
                "?w=1600&fit=crop"
            ),
            "country": "US",
            "published_at": "2019-03-15T00:00:00Z",
            "category": "Tech & AI Analysis · Science & Technology",
            "subscribers": 1_480_000,
            "total_views": 124_600_000,
            "video_count": 318,
            "keywords": ["AI", "Quantum Computing", "Robotics", "Machine Learning"],
        },
        "kpis": {
            "subscribers": {"value": 1_480_000, "delta": None, "delta_pct": None},
            "total_views": {"value": 124_600_000, "delta": None, "delta_pct": None},
            "catalog_scale": {"value": 318, "cadence": "~2.1 uploads/week"},
            "engagement_rate": {"value": 0.0864},
            "analyzed_nodes": {"value": 482_900, "delta": None},
            "avg_views_per_upload": {"value": 391_800},
        },
        "audience_trajectory": [
            {"date": "2025-10-01", "views": 18000, "forecast": 20000},
            {"date": "2025-10-06", "views": 23000, "forecast": 24000},
            {"date": "2025-10-12", "views": 20000, "forecast": 30000},
            {"date": "2025-10-18", "views": 36000, "forecast": 36000},
            {"date": "2025-10-24", "views": 34000, "forecast": 43000},
            {"date": "2025-10-30", "views": 48000, "forecast": 49000},
            {"date": "2025-11-05", "views": 44000, "forecast": 55000},
            {"date": "2025-11-11", "views": 62000, "forecast": 62000},
            {"date": "2025-11-17", "views": 55000, "forecast": 69000},
            {"date": "2025-11-20", "views": 75000, "forecast": 76000},
        ],
        "release_velocity": [
            {"number": 318, "title": "AGI Reasoning", "views": 812_000, "views_per_day": 46400.0, "vs_avg_pct": 42.3},
            {"number": 317, "title": "Quantum Mobile", "views": 490_000, "views_per_day": 20416.0, "vs_avg_pct": 18.1},
            {"number": 316, "title": "Neural Compression", "views": 280_000, "views_per_day": 10769.0, "vs_avg_pct": -4.2},
            {"number": 315, "title": "Solid State Q-Bits", "views": 102_000, "views_per_day": 2838.0, "vs_avg_pct": -31.4},
        ],
        "top_videos": [
            {
                "title": "AGI 2025: True Reasoning?",
                "views": 1_800_000,
                "likes": 98_400,
                "comments": 8_400,
                "thumbnail": "https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=300&h=170&fit=crop",
                "published_at": "2025-11-01T00:00:00Z",
            },
            {
                "title": "Quantum Supremacy Explained",
                "views": 942_000,
                "likes": 96_800,
                "comments": 4_100,
                "thumbnail": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=300&h=170&fit=crop",
                "published_at": "2025-10-15T00:00:00Z",
            },
            {
                "title": "Neural Compression Deep Dive",
                "views": 620_000,
                "likes": 54_100,
                "comments": 2_900,
                "thumbnail": "https://images.unsplash.com/photo-1635070041078-e363dbe005cb?w=300&h=170&fit=crop",
                "published_at": "2025-10-01T00:00:00Z",
            },
        ],
        "sentiment": {
            "positive": 72.0,
            "neutral": 19.0,
            "negative": 9.0,
            "total_analyzed": 482_900,
        },
        "emotions": {
            "joy": 41.0,
            "curiosity": 28.0,
            "neutral": 14.0,
            "skepticism": 7.0,
            "frustration": 5.0,
            "sadness": 3.0,
            "fear": 2.0,
        },
        "topics": [
            {"tag": "#QuantumComputing", "count": 1240},
            {"tag": "#AGI2025", "count": 980},
            {"tag": "#PyTorch", "count": 714},
            {"tag": "#Robotics", "count": 603},
            {"tag": "#LatencyOptimization", "count": 421},
            {"tag": "#OpenWeights", "count": 318},
        ],
        "high_repetition_inquiry": {
            "question": (
                "Will thermal throttling on 2nm mobile chips compromise "
                "on-device transformer reasoning depth?"
            ),
            "count": 47,
            "suggested_reply": (
                "Great question! We cover thermal performance vs. model depth "
                "trade-offs in our latest video — check the description for the timestamp."
            ),
        },
        "comments": [
            {
                "author": "Elena Quantum",
                "handle": "@elena_quantum",
                "text": "The comparison at 14:22 regarding tensor processing is fascinating...",
                "intent": "POSITIVE",
                "sentiment": "positive",
                "published_at": "2025-11-02T14:22:00Z",
                "avatar_initials": "EL",
            },
            {
                "author": "Dev Karl",
                "handle": "@dev_karl",
                "text": "Have you benchmarked memory bandwidth on the latest architecture?",
                "intent": "INQUIRY",
                "sentiment": "neutral",
                "published_at": "2025-11-02T16:05:00Z",
                "avatar_initials": "DK",
            },
            {
                "author": "Sergey Neuro",
                "handle": "@sergey_neuro",
                "text": "I would challenge the claim that latency is predictable across workloads...",
                "intent": "CONSTRUCTIVE",
                "sentiment": "neutral",
                "published_at": "2025-11-03T09:11:00Z",
                "avatar_initials": "SN",
            },
            {
                "author": "Marcus Arc",
                "handle": "@marcus_arc",
                "text": "SMAP telemetry charts align with our research findings — impressive work.",
                "intent": "POSITIVE",
                "sentiment": "positive",
                "published_at": "2025-11-03T11:48:00Z",
                "avatar_initials": "MA",
            },
        ],
        "geography": {
            "estimated": True,
            "distribution": [
                {"region": "United States", "pct": 42.0},
                {"region": "Germany", "pct": 14.0},
                {"region": "United Kingdom", "pct": 12.0},
                {"region": "India", "pct": 11.0},
                {"region": "Rest of World", "pct": 21.0},
            ],
            "peak_window": "18:00 – 22:00 UTC",
        },
        "alerts": [],
    }
