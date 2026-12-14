# SMAP (Social Media Analytics Platform)

> **AI-Driven Social Media Telemetry & Intelligence Platform**

**SMAP** is an advanced, AI-powered social media intelligence dashboard engineered for conversational clarity and multi-dimensional audience telemetry. Transforming raw interactions into actionable insights, SMAP decodes social conversations across YouTube and Telegram, tracks audience trajectories, and provides high-fidelity sentiment telemetry.

---

## ⚡ Key Capabilities

- **Real-Time Telemetry HUD**: High-density analytics cockpit tracking views, engagement velocity, and subscriber trajectory.
- **AI Viewership Forecasting**: Multi-horizon predictive modeling contrasting actual telemetry against machine learning forecasts.
- **Sentiment & Neural Cognition**: Deep multi-vector lexical classification separating sentiment distributions (positive, neutral, negative) and nuanced emotional spectrums.
- **Parsed Comment Intelligence**: Live stream ingestion of user commentary categorized by feedback typology (inquiries, constructive remarks, positive signals, spam).
- **Geographic Topology & Activity Heatmaps**: Global audience distribution mapping with automated peak activity window detection.
- **Adaptive Cybernetic Interface**: Precision dark and light modes with fluid responsive layouts and collapsible sidebar navigation.
- **Modular Multi-Page Views**: Overview, Channel Analytics, Audience Insights, Sentiment Analysis, Emotion Analysis, Comments Intelligence, Topics & Trends, Reports, and Settings.

---

## 🛠️ Tech Stack

### Frontend
- **Framework**: [React 19](https://react.dev/)
- **Build Tooling**: [Vite](https://vite.dev/)
- **Routing**: Client-side HTML5 History Router
- **Visualizations**: [Recharts](https://recharts.org/)
- **Iconography**: [Lucide React](https://lucide.dev/)
- **Linter**: [Oxlint](https://oxc.rs/)

### Backend
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- **Persistence**: SQLite (snapshots & historical subscriber tracking)
- **NLP Models**:
  - Multilingual Sentiment: `cardiffnlp/twitter-xlm-roberta-base-sentiment`
  - 7-Vector Affective Emotion: `j-hartmann/emotion-english-distilroberta-base`
- **Topic Extraction**: YAKE Keyword Extractor
- **Question Clustering**: Scikit-Learn TF-IDF + Cosine Similarity
- **Platform Clients**: Google API Python Client (YouTube Data v3), Telethon (Telegram)

---

## 🚀 Getting Started

### 1. Backend Setup (FastAPI)

#### Prerequisites
- Python 3.10+ recommended

#### Step-by-step
```bash
# Navigate to the backend directory
cd backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

> [!NOTE]
> **Dependency Size Warning**: `torch` is a large package (~2 GB). The initial `pip install` may take several minutes depending on network bandwidth.

> [!NOTE]
> **Model Download Notice**: On the first live execution of the dashboard endpoint, Hugging Face transformer models (~1 GB total) will download automatically into local cache:
> - `cardiffnlp/twitter-xlm-roberta-base-sentiment`
> - `j-hartmann/emotion-english-distilroberta-base`
> Subsequent executions load the models instantly from cache.

#### Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Populate your credentials:
```env
YOUTUBE_API_KEY=your_youtube_api_key_here
TELEGRAM_API_ID=your_telegram_api_id_here
TELEGRAM_API_HASH=your_telegram_api_hash_here
```

*(Optional)* **Telegram First-Time Login**:
If utilizing Telegram credentials, execute the one-time interactive login script to authenticate and generate `smap_telegram.session`:
```bash
python -m app.services.telegram_first_login
```

#### Run the Backend Server
```bash
uvicorn app.main:app --reload --port 8000
```
- API Base URL: `http://localhost:8000`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`

---

### 2. Frontend Setup (React + Vite)

#### Prerequisites
- Node.js (v18+ recommended)
- npm, pnpm, or yarn

#### Step-by-step
```bash
# In the project root
npm install

# Copy frontend environment example if needed
cp .env.example .env

# Launch Vite development server
npm run dev
```
Open your browser at `http://localhost:5173`.

#### Production Build & Linting
```bash
# Type & code quality check
npm run lint

# Build optimized production bundle
npm run build

# Preview production build locally
npm run preview
```

---

## 📁 Project Structure

```
├── backend/
│   ├── requirements.txt         # Backend Python dependencies
│   ├── .env.example             # Backend environment template
│   ├── README.md                # Dedicated backend documentation
│   └── app/
│       ├── main.py              # FastAPI application & health router
│       ├── config.py            # Pydantic environment configuration
│       ├── schemas.py           # Request / Response Pydantic contracts
│       ├── db.py                # SQLite snapshot store
│       ├── cache.py             # In-memory TTL cache (60s)
│       ├── mock_data.py         # Fallback demonstration payload
│       ├── routers/
│       │   ├── dashboard.py     # Main telemetry HUD & sub-slice endpoints
│       │   ├── youtube.py       # Channel snapshot history endpoint
│       │   ├── telegram.py      # Telegram telemetry router
│       │   └── reports.py       # JSON & CSV report generator
│       └── services/
│           ├── youtube_client.py# Cheapest-first YouTube resolver
│           ├── telegram_client.py# Telethon channel & comment scraper
│           ├── sentiment.py     # Multilingual RoBERTa sentiment
│           ├── emotion.py       # 7-vector emotional affect mapping
│           ├── intent.py        # Comment intent classification
│           ├── topics.py        # YAKE keyword extraction
│           ├── inquiries.py     # High-repetition question clustering
│           ├── forecast.py      # Linear regression view forecasting
│           ├── geo.py           # Language-based geo estimation
│           └── metrics.py       # Engagement rate, cadence, velocity
├── public/                      # Static assets and icons
├── src/
│   ├── api/
│   │   └── client.js            # Frontend REST client
│   ├── hooks/
│   │   └── useDashboardData.js  # Telemetry ingestion & polling hook
│   ├── pages/
│   │   ├── Overview.jsx         # Live telemetry cockpit
│   │   ├── ChannelAnalytics.jsx # Longitudinal snapshot metrics
│   │   ├── AudienceInsights.jsx # Geographic & retention analysis
│   │   ├── SentimentAnalysis.jsx# Polarity and comment signals
│   │   ├── EmotionAnalysis.jsx  # Cognitive 7-vector affect
│   │   ├── CommentsIntelligence.jsx # Searchable & filterable comment feed
│   │   ├── TopicsAndTrends.jsx  # Keyphrase clustering & questions
│   │   ├── Reports.jsx          # JSON, CSV & PDF export center
│   │   └── Settings.jsx         # Telemetry configuration & diagnostics
│   ├── router/
│   │   ├── context.js           # HTML5 routing context & hooks
│   │   └── index.jsx            # Router primitives (Routes, Route, NavLink)
│   ├── utils/
│   │   └── exportPdf.js         # Client-side PDF generator
│   ├── App.css                  # Cybernetic design system & HUD styling
│   ├── App.jsx                  # Root layout shell
│   ├── index.css                # Typography & root resets
│   └── main.jsx                 # Client entry point
├── docs/
│   └── data-contract.md         # Full frontend & backend data specification
├── index.html                   # HTML metadata & viewport shell
├── package.json                 # Node package manifest
└── vite.config.js               # Vite build configuration
```

---

## 📄 License

Private & Confidential · SMAP Architecture
