# SMAP Backend

FastAPI backend for the SMAP (Social Media Analytics Platform) — YouTube & Telegram intelligence dashboard.

---

## Directory Structure

```
backend/
├── requirements.txt
├── .env.example
├── app/
│   ├── main.py          # FastAPI app, CORS, lifespan, /api/health
│   ├── config.py        # Settings (pydantic-settings, reads .env)
│   ├── schemas.py       # All Pydantic request/response models
│   ├── db.py            # SQLite (aiosqlite) snapshot store
│   ├── cache.py         # In-memory TTL cache (60 s)
│   ├── mock_data.py     # Full mock DashboardResponse (is_mock=true)
│   ├── routers/
│   │   ├── dashboard.py # GET /api/dashboard (main orchestrator)
│   │   ├── youtube.py   # GET /api/channel/{id}/history
│   │   ├── telegram.py  # Placeholder
│   │   └── reports.py   # GET /api/report (JSON/CSV)
│   └── services/
│       ├── youtube_client.py      # Channel resolution + data fetch
│       ├── telegram_client.py     # Telethon channel + posts + comments
│       ├── telegram_first_login.py# One-time Telegram auth script
│       ├── sentiment.py           # cardiffnlp multilingual sentiment
│       ├── emotion.py             # j-hartmann emotion (7 labels)
│       ├── intent.py              # Heuristic comment intent tagging
│       ├── topics.py              # YAKE keyword extraction
│       ├── inquiries.py           # TF-IDF question clustering
│       ├── forecast.py            # Linear regression trajectory forecast
│       ├── geo.py                 # Language-based geo estimation
│       └── metrics.py             # Engagement rate, cadence, velocity, peak window
```

---

## Setup

### 1. Create a virtual environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** `torch` is a large package (~2 GB). The first `pip install` will take several minutes.

> **Note:** On first run of the dashboard endpoint, the NLP models are downloaded automatically from Hugging Face (~1 GB total):
> - `cardiffnlp/twitter-xlm-roberta-base-sentiment`
> - `j-hartmann/emotion-english-distilroberta-base`
>
> Subsequent runs use the cached models.

### 3. Configure environment variables

```bash
cp .env.example .env
# Then edit .env and fill in your keys:
```

```env
YOUTUBE_API_KEY=AIza...
TELEGRAM_API_ID=1234567
TELEGRAM_API_HASH=abcdef...
```

**Running without any keys:** The backend starts and returns mock data with `is_mock: true`. No keys required for demo mode.

### 4. Telegram first-login (one time only)

If you configure Telegram credentials, authenticate once to persist the session:

```bash
python -m app.services.telegram_first_login
```

This creates `smap_telegram.session` which is reused on all subsequent requests.

### 5. Start the backend

```bash
uvicorn app.main:app --reload --port 8000
```

The API is available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

---

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check, key status, latency, mode |
| GET | `/api/dashboard` | Full dashboard payload (main endpoint) |
| GET | `/api/comments` | Sliced parsed comments intelligence feed |
| GET | `/api/topics` | Sliced topic hashtag chips & high repetition inquiry |
| GET | `/api/sentiment` | Sliced sentiment polarity distribution |
| GET | `/api/emotions` | Sliced 7-vector emotional spectrum |
| GET | `/api/channel/{id}/history` | Historical snapshots for a channel |
| GET | `/api/report` | Export dashboard data as JSON or CSV |

### `/api/dashboard` parameters

| Param | Default | Values | Description |
|-------|---------|--------|-------------|
| `source` | `youtube` | `youtube`, `telegram` | Platform |
| `query` | `""` | channel ID, URL, @handle, or name | Channel to look up |
| `range` | `30d` | `24h`, `7d`, `30d`, `90d` | Time window |
| `depth` | `quick` | `quick`, `deep` | Comment depth (quick: 5×100, deep: 10×300) |
| `refresh` | `false` | `true`, `false` | Bypass 60s cache |

---

## Channel Resolution Order (YouTube)

To minimise quota usage, channels are resolved cheapest-first:

1. **Channel ID** starting with `UC…` → `channels.list(id=…)` — 1 quota unit
2. **YouTube URL** (channel, @handle, /c/, /user/) → parsed and re-routed
3. **@handle** → `channels.list(forHandle=…)` — 1 quota unit
4. **Plain name** → `search.list` — 100 quota units (last resort)

Results are cached for 60 seconds per channel ID.

---

## Error Responses

| Scenario | HTTP | Detail |
|----------|------|--------|
| Channel not found | 404 | `"Channel not found: 'query'"` |
| Quota exceeded | 404 | `"YouTube API quota exceeded…"` |
| Comments disabled | *(skipped silently per video)* | — |
| Telegram not authorised | 404 | `"Telegram session not authorised. Run the first-login script."` |
| No API key | 200 | Mock response with `is_mock: true` |
