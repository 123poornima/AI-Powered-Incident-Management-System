# 🛡️ AI-Powered Incident Management System

A full-stack incident management app with an AI engine that **auto-classifies
severity & category**, **suggests resolutions**, and **summarizes incidents** —
all running fully offline with no API key required.

## Tech Stack

| Layer     | Technology                                   |
| --------- | -------------------------------------------- |
| Backend   | FastAPI, SQLAlchemy, SQLite, Pydantic        |
| Frontend  | React 18 + Vite                              |
| AI Engine | Pluggable rule-based provider (offline mock) |

The AI engine is **pluggable**: `backend/app/ai_service.py` defines an
`AIProvider` interface. The default `MockAIProvider` is a deterministic,
keyword/heuristic engine. Swap in OpenAI/Azure by implementing the interface
and registering it in `get_ai_service()` (set `AI_PROVIDER` in the environment).

## Features

- **Auto-classification** — severity (`critical/high/medium/low`) and category
  (`infrastructure/network/security/database/application/other`) inferred from
  the incident text on creation.
- **AI summaries** — concise summary generated per incident.
- **Suggested resolutions** — category-specific remediation playbooks.
- **Live AI preview** — see the AI analysis before you file the incident.
- **Full CRUD** — create, list, view, update status/severity/category, delete.
- **Re-run AI** — re-analyze an incident after editing its description.

## Project Structure

```
incident-management/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app + CORS + routers
│   │   ├── config.py         # Settings (DB URL, AI provider)
│   │   ├── database.py       # SQLAlchemy engine/session
│   │   ├── models.py         # Incident ORM model + enums
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── ai_service.py     # Pluggable AI engine (rule-based default)
│   │   └── routers/
│   │       ├── incidents.py  # CRUD + /reanalyze
│   │       └── ai.py         # /analyze, /summarize
│   ├── seed.py               # Sample data
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── api.js
    │   └── components/
    └── package.json
```

## Getting Started

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed.py          # optional: sample incidents
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- API: http://localhost:8000
- Interactive docs (Swagger): http://localhost:8000/docs

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

- App: http://localhost:5173 (proxies `/api` to the backend on port 8000)

## API Reference

| Method | Endpoint                         | Description                          |
| ------ | -------------------------------- | ------------------------------------ |
| GET    | `/api/health`                    | Health check                         |
| GET    | `/api/incidents`                 | List incidents                       |
| POST   | `/api/incidents`                 | Create (AI auto-fills fields)        |
| GET    | `/api/incidents/{id}`            | Get one                              |
| PUT    | `/api/incidents/{id}`            | Update                               |
| DELETE | `/api/incidents/{id}`            | Delete                               |
| POST   | `/api/incidents/{id}/reanalyze`  | Re-run AI analysis                   |
| POST   | `/api/ai/analyze`                | Analyze free text (no DB write)      |
| POST   | `/api/ai/summarize`              | Summarize free text                  |

### Example

```bash
curl -X POST http://localhost:8000/api/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{"title":"Database replication lag increasing","description":"Postgres replica falling behind, slow queries piling up."}'
```

```json
{
  "severity": "high",
  "category": "database",
  "summary": "Database replication lag increasing: Postgres replica falling behind, slow queries piling up.",
  "suggested_resolution": "Check active connections and slow queries, verify replication lag, ..."
}
```

## Swapping in a Real LLM

1. Implement `AIProvider` (methods: `analyze`, `summarize`, `suggest_resolution`)
   in `backend/app/ai_service.py`.
2. Register it in `get_ai_service()` keyed on `settings.ai_provider`.
3. Set `AI_PROVIDER=<your_provider>` (and provider credentials) in a `.env` file
   in `backend/`.

No frontend changes are required — the API contract stays the same.
