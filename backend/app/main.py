"""
SMAP FastAPI application.

Start with:
    cd backend
    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

import asyncio
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .routers import dashboard, youtube, telegram, reports


# ── lifespan ──────────────────────────────────────────────────────────────────

def _background_warmup_sync():
    try:
        from .services import sentiment as svc_sentiment, emotion as svc_emotion
        svc_sentiment.warmup()
        svc_emotion.warmup()
        print("[Lifespan] Background NLP model warm-up complete.", flush=True)
    except Exception as exc:
        print(f"[Lifespan] Model warm-up warning: {exc}", flush=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    # Pre-load sentiment and emotion models in a daemon thread so port 8000 is available immediately
    t = threading.Thread(target=_background_warmup_sync, daemon=True)
    t.start()
    yield


# ── app ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="SMAP API",
    description="Social Media Analytics Platform — YouTube & Telegram intelligence backend.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── routers ───────────────────────────────────────────────────────────────────

app.include_router(dashboard.router, prefix="/api")
app.include_router(youtube.router,   prefix="/api")
app.include_router(telegram.router,  prefix="/api")
app.include_router(reports.router,   prefix="/api")


# ── health ────────────────────────────────────────────────────────────────────

_start_time = time.time()


@app.get("/api/health", tags=["meta"])
async def health():
    import asyncio
    t0 = time.perf_counter()
    await asyncio.sleep(0)
    latency_ms = max(0.5, round((time.perf_counter() - t0) * 1000, 1))

    return {
        "status": "ok",
        "version": "0.1.0",
        "uptime_seconds": round(time.time() - _start_time, 1),
        "latency_ms": latency_ms,
        "keys_configured": {
            "youtube": bool(settings.YOUTUBE_API_KEY),
            "telegram": bool(settings.TELEGRAM_API_ID and settings.TELEGRAM_API_HASH),
        },
        "mode": (
            "live"
            if (settings.YOUTUBE_API_KEY or settings.TELEGRAM_API_ID)
            else "mock"
        ),
    }


@app.get("/api/health/ping", include_in_schema=False)
async def ping():
    return {"pong": True}
