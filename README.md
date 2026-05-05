# Newsletter AI Studio — Full Stack

**React + Vite frontend · FastAPI backend · 6 real Claude agents · SSE streaming**

---

## Architecture

```
newsletter-full/
├── backend/             ← FastAPI + 6 real Claude agent pipeline
│   ├── main.py          ← Server with SSE streaming (/run/stream, /run)
│   ├── requirements.txt
│   └── agents/          ← Original Python agent modules (kept for reference)
│       ├── planner.py
│       ├── research.py
│       ├── audience.py
│       ├── writer.py
│       ├── optimizer.py
│       └── feedback.py
└── frontend/            ← React + Vite (black & white editorial UI)
    ├── src/
    │   ├── lib/api.js    ← SSE client (no API key in browser)
    │   └── components/
    │       ├── Studio.jsx
    │       ├── InputPanel.jsx
    │       ├── Pipeline.jsx
    │       ├── OutputPanel.jsx
    │       ├── NewsletterView.jsx
    │       ├── SocialView.jsx
    │       └── StrategyView.jsx
    └── package.json
```

---

## Setup

### 1. Backend

```bash
cd backend
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY=sk-ant-...

uvicorn main:app --reload --port 8000
```

The server starts at **http://localhost:8000**

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

---

## How It Works

When you submit a goal, the backend runs 5 Claude agents in sequence,
streaming real-time progress via Server-Sent Events (SSE):

| # | Agent | What it does |
|---|-------|-------------|
| 1 | **Planner** | Parses goal → content strategy, tone, cadence, KPIs |
| 2 | **Research** | Discovers 3 trending, specific content angles |
| 3 | **Audience** | Identifies best audience segment + messaging angle |
| 4 | **Writer** | Writes newsletter, LinkedIn post, and Twitter thread |
| 5 | **Optimizer** | Scores content and generates subject lines + strategy |

The frontend shows live pipeline progress, then displays:
- **Newsletter** tab: Full formatted newsletter with hook, body, insight, tip, CTA, and scores
- **Social Media** tab: LinkedIn post + Twitter thread with one-click copy
- **Strategy** tab: Subject line variants, best send time, KPIs, follow-up topics

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/run/stream` | Full pipeline with SSE streaming |
| POST | `/run` | Full pipeline (blocking) |
| GET | `/health` | Health check |

### SSE Event Stream (`/run/stream`)

```
event: step   data: {"step":"planner",   "status":"active"}
event: step   data: {"step":"planner",   "status":"done", "data":{...}}
event: step   data: {"step":"research",  "status":"active"}
event: step   data: {"step":"research",  "status":"done", "data":{"topic":"..."}}
event: step   data: {"step":"audience",  "status":"active"}
event: step   data: {"step":"audience",  "status":"done"}
event: step   data: {"step":"writer",    "status":"active"}
event: step   data: {"step":"writer",    "status":"done"}
event: step   data: {"step":"optimizer", "status":"active"}
event: step   data: {"step":"optimizer", "status":"done"}
event: result data: { full result JSON }
```

### Request body (POST /run/stream)

```json
{
  "goal": "Grow my AI newsletter to 10k subscribers",
  "tone": "Authoritative",      // optional override
  "audience": "Professionals",  // optional override
  "length": "standard"          // "concise" | "standard" | "long"
}
```

---

## Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `ANTHROPIC_API_KEY` | **Yes** | — |
| `VITE_BACKEND_URL` | No | `http://localhost:8000` |

For production frontend, set `VITE_BACKEND_URL` to your deployed backend URL in a `.env` file:
```
VITE_BACKEND_URL=https://your-backend.railway.app
```
