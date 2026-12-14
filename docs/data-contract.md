# SMAP — Data Contract

> Canonical reference mapping every UI data structure in the current frontend to the planned API response schema.

---

## 1. Current Hardcoded Data Structures

All data currently lives inside `src/App.jsx` as module-level constants or inline literals.

### 1.1 `navigation` (module const, line 18)

Sidebar navigation items.

| Index | Type | Description |
|-------|------|-------------|
| 0 | `string` | Display label (e.g. `"Overview"`) |
| 1 | `LucideIcon` | Icon component from `lucide-react` |

```ts
// Shape
type NavigationItem = [label: string, icon: LucideIcon];
const navigation: NavigationItem[]; // 9 items
```

**Values:** Overview · Channel Analytics · Audience Insights · Sentiment Analysis · Emotion Analysis · Comments Intelligence · Topics & Trends · Reports · Settings

---

### 1.2 `growthData` (module const, line 30)

Data points for the *Audience Trajectory* area chart (Recharts `AreaChart`).

| Field | Type | Description |
|-------|------|-------------|
| `day` | `string` | Day label on x-axis (e.g. `"01"`, `"06"`) |
| `views` | `number` | Actual view count (thousands, un-labelled) |
| `forecast` | `number` | AI-forecast view count |

```ts
type GrowthDatum = { day: string; views: number; forecast: number };
const growthData: GrowthDatum[]; // 10 data points
```

---

### 1.3 `sentimentData` (module const, line 43)

Sentiment donut chart segments (Recharts `PieChart`).

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Sentiment label (`Positive` / `Neutral` / `Negative`) |
| `value` | `number` | Percentage of total |
| `color` | `string` | Hex colour for the chart segment |

```ts
type SentimentDatum = { name: string; value: number; color: string };
const sentimentData: SentimentDatum[]; // 3 items — sum = 100
```

---

### 1.4 `emotions` (module const, line 49)

Emotion spectrum horizontal bar chart rows.

| Index | Type | Description |
|-------|------|-------------|
| 0 | `string` | Emotion label (e.g. `"Joy / Enthusiasm"`) |
| 1 | `number` | Percentage |

```ts
type EmotionItem = [label: string, pct: number];
const emotions: EmotionItem[]; // 7 items — sum = 100
```

**Labels:** Joy / Enthusiasm · Curiosity / Surprise · Neutral / Informative · Skepticism / Disgust · Frustration / Anger · Sadness · Fear / Caution

---

### 1.5 `videos` (module const, line 59)

Top-performing videos shown in the *Performance Index* panel.

| Field | Type | Description |
|-------|------|-------------|
| `title` | `string` | Video title |
| `views` | `string` | Formatted view count (e.g. `"1.8M"`) |
| `likes` | `string` | Formatted like count |
| `comments` | `string` | Formatted comment count |
| `image` | `string` | Unsplash photo ID used for thumbnail placeholder |

```ts
type Video = {
  title: string;
  views: string;   // formatted
  likes: string;    // formatted
  comments: string; // formatted
  image: string;    // Unsplash photo slug
};
const videos: Video[]; // 3 items
```

---

### 1.6 `kpis` (inline const inside `App()`, line 102)

Six stat cards rendered in the KPI grid.

| Index | Type | Description |
|-------|------|-------------|
| 0 | `string` | Title (e.g. `"SUBSCRIBERS"`) |
| 1 | `string` | Formatted value (e.g. `"1.48M"`) |
| 2 | `string` | Delta description (e.g. `"+18.4K (+4.2%)"`) |
| 3 | `LucideIcon` | Icon component |

```ts
type KpiItem = [title: string, value: string, delta: string, icon: LucideIcon];
const kpis: KpiItem[]; // 6 cards
```

| Title | Value | Delta | Icon |
|-------|-------|-------|------|
| SUBSCRIBERS | 1.48M | +18.4K (+4.2%) | `Users` |
| TOTAL VIEWS | 124.6M | +3.8M (+8.9%) | `Eye` |
| CATALOG SCALE | 318 Videos | 4th cycle · On Track | `Database` |
| ENGAGEMENT RATE | 8.64% | Top 5% Tier | `Zap` |
| ANALYZED TEXT NODES | 482.9K | +34.2K Parsed | `Brain` |
| AVG VIEWS / UPLOAD | 391.8K | +12.3% vs Peers | `Gauge` |

---

### 1.7 Inline Comment Data (line 451)

Hardcoded array literal inside JSX — parsed comment intelligence.

| Index | Type | Description |
|-------|------|-------------|
| 0 | `string` | Author initials (avatar text) |
| 1 | `string` | Handle (e.g. `"@elena_quantum"`) |
| 2 | `string` | Comment text body |
| 3 | `string` | Classification label (`POSITIVE` / `INQUIRY` / `CONSTRUCTIVE`) |

```ts
type InlineComment = [initials: string, handle: string, text: string, label: string];
// 4 items
```

---

### 1.8 Inline Geographic Distribution (line 472)

Hardcoded array literal — global audience distribution bars.

| Index | Type | Description |
|-------|------|-------------|
| 0 | `string` | Region name |
| 1 | `number` | Percentage of audience |

```ts
type GeoRow = [region: string, pct: number];
// 5 rows — sum = 100
```

**Values:** United States 42% · Germany 14% · United Kingdom 12% · India 11% · Rest of World 21%

---

### 1.9 Inline Release Velocity Data (line 336)

Hardcoded `<span>` elements inside JSX — not iterated from data.

| Field | Value |
|-------|-------|
| #315 | Solid State Q-Bits — +102K views |
| #316 | Neural Compression — +280K views |
| #317 | Quantum Mobile — +490K views |
| #318 | AGI Reasoning — +812K views |

---

### 1.10 Inline Topic Tags (line 428)

Hardcoded string array in JSX.

```ts
const tags: string[] = [
  '#QuantumComputing', '#AGI2025', '#PyTorch',
  '#Robotics', '#LatencyOptimization', '#OpenWeights'
];
```

---

### 1.11 Inline High-Repetition Inquiry (line 434)

Single hardcoded question with a suggested pinned reply label.

- **Question:** *"Will thermal throttling on 2nm mobile chips compromise on-device transformer reasoning depth?"*
- **Suggested reply:** label only (`✦ AI SUGGESTED PINNED REPLY`), no actual reply text.

---

### 1.12 Inline Channel Header Data (line 227)

Creator identity, verification, and metadata hardcoded directly in JSX:
- **Banner image:** Unsplash photo `photo-1518770660439-4636190af475`
- **Banner badge:** `● TELEMETRY SYNC: 12M AGO · DEMONSTRATION DATA`
- **Avatar portrait:** Unsplash photo `photo-1500648767791-00dcc994a43e`
- **Verification badge:** `◈ YT PARTNER VERIFIED · NODE #814-IX` (replaces with country + Active since YYYY-MM)
- **Channel name:** `Alex Vance | FutureTech Lab`
- **Category line:** `✣ Tech & AI Analysis · Science & Technology`
- **Description:** `Deconstructing breakthroughs in artificial intelligence, quantum computing and robotics through multi-modal telemetry and empirical testing pipelines.`
- **Mini stats:**
  - Subscribers: `1.48M`
  - Total Views: `124.6M`
  - Catalog: `318 Videos`
  - Telemetry Sync: `12m ago`

---

### 1.13 Inline Peak Heat Window (line 487)

- **Header / Window:** `◉ PEAK HEAT WINDOW` · `18:00 – 22:00 UTC`
- **Subtext:** `Illustrative audience activity window.` (to be computed from UTC comment timestamps)

---

### 1.14 Top Bar Controls & State (lines 149–186)

- **Platform/Source badge:** `<Play size={14} /> YOUTUBE INTEL` (dynamic toggle between YouTube and Telegram)
- **Search box:** `<Search size={15} />` with placeholder `"Search intelligence nodes, creators..."`
- **Date range dropdown:** `<CalendarDays size={13} /> Last 30 Days <ChevronDown size={12} />` (cycles/toggles `Last 30 Days` / `Last 7 Days` / `24H` / `90D`)
- **Bell icon:** Notification trigger showing alerts count
- **Theme toggle:** Moon/Sun icon toggling `dark` and `light` classes on `.app`

---

### 1.15 Sidebar & Navigation (lines 114–145)

- **Brand:** Logo icon (`Activity`) + `SMAP`
- **Navigation items:** 9 views (`Overview`, `Channel Analytics`, `Audience Insights`, `Sentiment Analysis`, `Emotion Analysis`, `Comments Intelligence`, `Topics & Trends`, `Reports`, `Settings`)
- **Sidebar status:**
  - Status indicator: `● DEMO STREAM ONLINE` (dynamic: `ONLINE` / `OFFLINE` / `MOCK MODE` based on `/api/health`)
  - Latency ping: `TELEMETRY PING 14ms` (measured round-trip latency to `/api/health`)

---

### 1.16 Hero Landing Section (lines 189–222)

- **Logo icon:** `Activity`
- **Eyebrow:** `[ SMAP ARCHITECTURE ]`
- **Title:** `SMAP`
- **Subtitle:** `Decode Conversations. Discover Intelligence.`
- **Description:** `AI-Powered YouTube Intelligence Platform engineering conversational clarity and multi-dimensional audience telemetry.`
- **Hero message pill:** `<Sparkles size={15} /> Transforming YouTube conversations into meaningful intelligence.`
- **Primary CTA button:** `INITIALIZE TELEMETRY HUD ↓` (scrolls smoothly to `#dashboard`)
- **Scroll indicator:** `SCROLL TO EXPLORE` with down chevron

---

### 1.17 Footer (lines 495–499)

- **Left text:** `SMAP · YOUTUBE INTELLIGENCE`
- **Right badge:** `FRONTEND DEMO · SAMPLE DATA ONLY` (dynamically replaced by `LIVE DATA` or `MOCK DATA` depending on `is_mock`)

---

## 2. API Response Contract

### 2.1 Primary Endpoint — `GET /api/dashboard`

Returns the full dashboard payload for a channel.

**Query Parameters:**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | `string` | No | Platform source (`youtube` \| `telegram`). Default `youtube` |
| `query` | `string` | No | Channel ID (`UC...`), URL, `@handle`, or name. Fallback to mock if empty or unconfigured |
| `range` | `string` | No | Time range (`24h`, `7d`, `30d`, `90d`). Default `30d` |
| `depth` | `string` | No | Analysis depth (`quick` \| `deep`). Default `quick` |
| `refresh` | `boolean` | No | Bypass 60s cache (`true` \| `false`). Default `false` |

**Response `200 OK`:**

```jsonc
{
  // ── Meta ──────────────────────────────────────────────────
  "source": "youtube" | "telegram",       // Platform source
  "is_mock": boolean,                      // true when serving demo/fallback data
  "fetched_at": string,                    // ISO 8601 timestamp of last data fetch

  // ── Channel Identity ─────────────────────────────────────
  "channel": {
    "id": string,                          // YouTube channel ID (e.g. "UC...")
    "name": string,                        // Display name
    "handle": string,                      // @handle
    "description": string,                 // Channel description
    "avatar_url": string,                  // Profile image URL
    "banner_url": string,                  // Channel banner URL
    "country": string,                     // ISO 3166-1 alpha-2 (e.g. "US")
    "published_at": string,                // ISO 8601 — channel creation date
    "category": string,                    // YouTube category label
    "subscribers": number,                 // Current subscriber count
    "total_views": number,                 // Lifetime view count
    "video_count": number,                 // Total published videos
    "keywords": string[]                   // Channel-level keywords
  },

  // ── KPI Cards ─────────────────────────────────────────────
  "kpis": {
    "subscribers": {
      "value": number,                     // Current count
      "delta": number | null,              // Absolute change in period (nullable if first fetch)
      "delta_pct": number | null           // Percentage change in period
    },
    "total_views": {
      "value": number,
      "delta": number | null,
      "delta_pct": number | null
    },
    "catalog_scale": {
      "value": number,                     // Total video count
      "cadence": string                    // Human-readable cadence note (e.g. "4th cycle · On Track")
    },
    "engagement_rate": {
      "value": number                      // Decimal ratio (e.g. 0.0864 = 8.64%)
    },
    "analyzed_nodes": {
      "value": number,                     // Total text nodes parsed
      "delta": number | null               // New nodes parsed in period
    },
    "avg_views_per_upload": {
      "value": number                      // Average views per video
    }
  },

  // ── Audience Trajectory ───────────────────────────────────
  "audience_trajectory": [
    {
      "date": string,                      // ISO 8601 date (e.g. "2025-11-01")
      "views": number,                     // Actual views on that date
      "forecast": number | null            // AI-predicted views; null if no forecast available
    }
    // ... one entry per day in the selected range
  ],

  // ── Release Velocity ──────────────────────────────────────
  "release_velocity": [
    {
      "number": number,                    // Video sequence number (e.g. 315)
      "title": string,                     // Video title
      "views": number,                     // Total views
      "views_per_day": number,             // Views / days since publish
      "vs_avg_pct": number                 // % difference vs channel average
    }
    // ... recent uploads, newest last
  ],

  // ── Top Videos ────────────────────────────────────────────
  "top_videos": [
    {
      "title": string,                     // Video title
      "views": number,                     // Raw view count (not formatted)
      "likes": number,                     // Raw like count
      "comments": number,                  // Raw comment count
      "thumbnail": string,                 // Thumbnail URL
      "published_at": string               // ISO 8601
    }
    // ... up to 10 videos, sorted by views desc
  ],

  // ── Sentiment ─────────────────────────────────────────────
  "sentiment": {
    "positive": number,                    // Percentage (0-100)
    "neutral": number,
    "negative": number,
    "total_analyzed": number               // Total comments analysed
  },

  // ── Emotions ──────────────────────────────────────────────
  "emotions": {
    "joy": number,                         // Percentage (0-100)
    "curiosity": number,
    "neutral": number,
    "skepticism": number,
    "frustration": number,
    "sadness": number,
    "fear": number
  },

  // ── Topics ────────────────────────────────────────────────
  "topics": [
    {
      "tag": string,                       // Hashtag / topic label (e.g. "#QuantumComputing")
      "count": number                      // Occurrence count across comments
    }
    // ... sorted by count desc
  ],

  // ── High-Repetition Inquiry ───────────────────────────────
  "high_repetition_inquiry": {             // null if none detected
    "question": string,                    // Most-repeated question text
    "count": number,                       // How many times it appeared
    "suggested_reply": string              // AI-generated suggested response
  } | null,

  // ── Comments ──────────────────────────────────────────────
  "comments": [
    {
      "author": string,                    // Display name
      "handle": string,                    // @handle
      "text": string,                      // Full comment body
      "intent": string,                    // POSITIVE | NEGATIVE | NEUTRAL | INQUIRY | CONSTRUCTIVE | SPAM
      "sentiment": string,                 // positive | neutral | negative
      "published_at": string,              // ISO 8601
      "avatar_initials": string            // Two-letter uppercase avatar initials (e.g. "EL")
    }
    // ... up to 50, sorted by relevance
  ],

  // ── Geography ─────────────────────────────────────────────
  "geography": {
    "estimated": boolean,                  // true = inferred from language/timezone heuristics
    "distribution": [
      {
        "region": string,                  // Region / country name
        "pct": number                      // Percentage of audience (0-100)
      }
    ],
    "peak_window": string                  // Peak activity window (e.g. "18:00–22:00 UTC")
  },

  // ── Alerts ────────────────────────────────────────────────
  "alerts": [
    {
      "type": string,                      // Alert category (e.g. "spike", "anomaly", "milestone")
      "message": string                    // Human-readable alert text
    }
  ]
}
```

#### Nullable / Optional Fields

| Field | Nullable? | Notes |
|-------|-----------|-------|
| `kpis.subscribers.delta` | Yes | `null` on first fetch (no prior period to compare) |
| `kpis.subscribers.delta_pct` | Yes | Same as above |
| `kpis.total_views.delta` | Yes | Same |
| `kpis.total_views.delta_pct` | Yes | Same |
| `kpis.analyzed_nodes.delta` | Yes | `null` if only one scan has been performed |
| `audience_trajectory[].forecast` | Yes | `null` for dates where forecast model has no prediction |
| `high_repetition_inquiry` | Yes | `null` when no repeated question is detected |
| `channel.banner_url` | Optional | May be empty string if channel has no banner |
| `channel.country` | Optional | May be empty string if not set by creator |
| `alerts` | No | Always present; empty array `[]` when no alerts |
| `topics` | No | Always present; empty array `[]` when no topics |

---

### 2.2 Supplementary Endpoints

#### `GET /api/health`

Server health check.

```jsonc
{
  "status": "ok" | "degraded" | "error",
  "version": string,            // Semver (e.g. "0.1.0")
  "uptime_seconds": number,
  "latency_ms": number | null,  // Measured round-trip latency in ms
  "keys_configured": {
    "youtube": boolean,
    "telegram": boolean
  },
  "mode": "live" | "mock"
}
```

---

#### `GET /api/channel/{id}/history`

Historical snapshots for trend charts over longer ranges.

**Path Parameters:** `id` — YouTube channel ID.

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `metric` | `string` | `views` | One of `views`, `subscribers`, `engagement` |
| `range` | `string` | `90d` | Time range |
| `granularity` | `string` | `day` | `day` or `week` |

```jsonc
{
  "channel_id": string,
  "metric": string,
  "data": [
    { "date": string, "value": number }
  ]
}
```

---

#### `GET /api/comments`

Paginated, filtered comment list.

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `channel_id` | `string` | — | Required |
| `sentiment` | `string` | `all` | Filter: `positive`, `neutral`, `negative`, `all` |
| `intent` | `string` | `all` | Filter: `question`, `praise`, `critique`, `all` |
| `page` | `number` | `1` | Page number |
| `per_page` | `number` | `20` | Items per page (max 100) |

```jsonc
{
  "total": number,
  "page": number,
  "per_page": number,
  "comments": [
    {
      "author": string,
      "handle": string,
      "text": string,
      "intent": string,
      "sentiment": string,
      "published_at": string
    }
  ]
}
```

---

#### `GET /api/topics`

Topic cluster data.

**Query Parameters:** `channel_id` (required), `range` (optional, default `30d`).

```jsonc
{
  "channel_id": string,
  "range": string,
  "topics": [
    { "tag": string, "count": number, "trend": "rising" | "stable" | "declining" }
  ],
  "high_repetition_inquiry": {
    "question": string,
    "count": number,
    "suggested_reply": string
  } | null
}
```

---

#### `GET /api/sentiment`

Standalone sentiment breakdown.

**Query Parameters:** `channel_id` (required), `range` (optional).

```jsonc
{
  "channel_id": string,
  "range": string,
  "total_analyzed": number,
  "positive": number,
  "neutral": number,
  "negative": number,
  "history": [
    { "date": string, "positive": number, "neutral": number, "negative": number }
  ]
}
```

---

#### `GET /api/emotions`

Standalone emotion distribution.

**Query Parameters:** `channel_id` (required), `range` (optional).

```jsonc
{
  "channel_id": string,
  "range": string,
  "total_analyzed": number,
  "joy": number,
  "curiosity": number,
  "neutral": number,
  "skepticism": number,
  "frustration": number,
  "sadness": number,
  "fear": number
}
```

---

#### `GET /api/report`

Generate a downloadable PDF/JSON report.

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `channel_id` | `string` | — | Required |
| `format` | `string` | `pdf` | `pdf` or `json` |
| `range` | `string` | `30d` | Time range |
| `sections` | `string` | `all` | Comma-separated: `kpis,sentiment,emotions,topics,comments,geography` |

**Response:** `200 OK` with `Content-Type: application/pdf` or `application/json` depending on format. For PDF, the response body is the binary file. For JSON, the response mirrors the dashboard contract filtered to the requested sections.

---

## 3. Mapping: Hardcoded → API

| UI Component / Widget | Hardcoded Source (in `src/App.jsx`) | API Target / Field Path |
|---|---|---|
| **Top bar: Source badge** | Hardcoded `<Play /> YOUTUBE INTEL` | `source` (`"youtube"` \| `"telegram"`) |
| **Top bar: Search box** | `<input placeholder="Search..." />` | Dispatches `query=<input>` to `GET /api/dashboard` |
| **Top bar: Range toggle** | State `range` (`'Last 30 Days'`) | `range` param (`"24h"` \| `"7d"` \| `"30d"` \| `"90d"`) |
| **Top bar: Bell icon** | Static button with toast | Displays count of `alerts[]` |
| **Sidebar: Nav items** | `navigation` array (9 items) | Client-side routing to views |
| **Sidebar: Stream status** | `● DEMO STREAM ONLINE` | `/api/health` `status` (`ONLINE` / `OFFLINE` / `MOCK MODE`) |
| **Sidebar: Telemetry ping** | `TELEMETRY PING 14ms` | Measured ping latency to `/api/health` |
| **Hero section: Eyebrow** | `[ SMAP ARCHITECTURE ]` | Static branding header |
| **Hero: CTA button** | `INITIALIZE TELEMETRY HUD ↓` | Scrolls to `#dashboard` |
| **Channel card: Banner** | Static Unsplash image | `channel.banner_url` |
| **Channel card: Sync badge** | `● TELEMETRY SYNC: 12M AGO...` | `fetched_at` (formatted) + `is_mock` indicator |
| **Channel card: Avatar** | Static Unsplash portrait | `channel.avatar_url` |
| **Channel card: Verified node** | `◈ YT PARTNER VERIFIED · NODE #814-IX` | `channel.country` + `" · Active since "` + `channel.published_at` (YYYY-MM) |
| **Channel card: Name & Category** | Alex Vance \| FutureTech Lab | `channel.name` & `channel.category` |
| **Channel card: Description** | Static paragraph | `channel.description` |
| **Channel card: Mini stats** | Hardcoded 4 stats | `channel.subscribers`, `channel.total_views`, `channel.video_count`, `fetched_at` |
| **6 KPI cards** | `kpis` array (Subscribers, Views, Catalog, Engagement, Nodes, Avg Views) | `kpis.subscribers`, `kpis.total_views`, `kpis.catalog_scale`, `kpis.engagement_rate`, `kpis.analyzed_nodes`, `kpis.avg_views_per_upload` |
| **KPI subtexts** | Hardcoded deltas & peer rankings | Computed deltas vs previous snapshot in SQLite; cadence from video frequency |
| **Audience Trajectory** | `growthData` (10 hardcoded days) | `audience_trajectory[]` (`date`, `views`, `forecast`) |
| **Trajectory range tabs** | Hardcoded buttons (24H, 7D, 30D, 90D) | Synchronized with `range` query param |
| **Release Velocity Chrono-Index** | 4 hardcoded `<span>` elements | `release_velocity[]` (upload #, title, views/day, vs avg %) |
| **Performance Index (Apex Videos)** | `videos` array (3 items) | `top_videos[]` (title, thumbnail, views, likes, comments) |
| **Sentiment Telemetry donut** | `sentimentData` (72% pos, 19% neu, 9% neg) | `sentiment.positive`, `sentiment.neutral`, `sentiment.negative`, `sentiment.total_analyzed` |
| **Emotion Spectrum bars** | `emotions` array (7 emotions) | `emotions.joy`, `curiosity`, `neutral`, `skepticism`, `frustration`, `sadness`, `fear` |
| **Topical Clustering tags** | Hardcoded array of 6 hashtags | `topics[]` (`tag`, `count`) |
| **High Repetition Inquiry** | Hardcoded question card | `high_repetition_inquiry.question`, `count`, `suggested_reply` |
| **Parsed Comment Intelligence** | Inline array of 4 comments | `comments[]` (`author`, `handle`, `text`, `intent`, `avatar_initials`) |
| **Geographic Topology** | Inline array of 5 countries/regions | `geography.distribution[]` (`region`, `pct`) + `geography.estimated` flag |
| **Peak Heat Window** | `18:00 – 22:00 UTC` | `geography.peak_window` (computed from comment timestamps) |
| **Footer badge** | `FRONTEND DEMO · SAMPLE DATA ONLY` | `is_mock ? "MOCK DATA" : "LIVE DATA"` |
