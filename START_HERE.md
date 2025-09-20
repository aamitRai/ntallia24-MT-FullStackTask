---
## 1. Objective

Build a small, production-minded **AI-assisted to-do application** in **3 hours**. Implement a **FastAPI** backend and a **React** SPA frontend. Produce **day** and **week** summaries of tasks using **Google Gemini** or a documented **mock** fallback.

---

## 2. What you receive (starter files already in the repository)

```
backend/
  app/
    ai.py               # AI summaries endpoints (day/week) with Gemini or mock
    auth.py             # Minimal JWT auth: register, login, me
    main.py             # FastAPI app, CORS, health, background job
    settings.py         # Env-based configuration
    tasks.py            # In-memory task CRUD
    ws.py               # WebSocket endpoint: /ws/activity (expects client pings)
  pyproject.toml

frontend/
  index.html
  vite.config.js
  package.json
  src/
    App.jsx
    AuthContext.jsx
    api.js
    main.jsx
    pages/
      Login.jsx
      Dashboard.jsx
    styles.css

backend/app/tests/
  test_smoke.py         # Health + auth smoke tests

START_HERE.md           # This file
.env.example            # Example environment variables
README.md               # Admin overview
CANDIDATE_INSTRUCTIONS.md  # Short brief (mirrors this file)
EVALUATION_RUBRIC.md       # Scoring guide
```

**Storage** uses in-memory data structures to keep the exercise feasible in 3 hours. You may keep this design. SQLite is optional if you prefer.

**WebSocket contract.** The server at `/ws/activity` sends an update **after** receiving a message from the client. Send a simple “ping” every 5 seconds; the server replies with:

```json
{ "open": n, "due_today": n, "overdue": n, "clients": n }
```

---

## 3. Files not provided in the repository

You may add these during the 3-hour window (recommended but optional):

### 3.1 `.gitignore` (recommended)

```gitignore
# Python
__pycache__/
*.pyc
.venv/
.env

# Node
node_modules/
dist/

# OS
.DS_Store
```

### 3.2 `.github/workflows/ci.yml` (optional bonus)

A minimal CI that runs backend smoke tests and a frontend build:

```yaml
name: CI
on:
  push:
    branches: [ main, master ]
  pull_request:
jobs:
  backend:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: backend } }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -e .
      - run: python -m pytest -q
  frontend:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: frontend } }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20', cache: 'npm', cache-dependency-path: frontend/package.json }
      - run: npm ci
      - run: npm run build
```

Adding CI earns rubric credit. It is not mandatory.

---

## 4. Timebox and gating (mandatory)

1. **Fork** this repository to your GitHub account.
2. **Start**: commit a **blank file named `START.md`** on your default branch. This marks the start time.
3. **End**: commit a **file named `END.md`**. This marks the end time.
4. Review includes only commits with timestamps **between** `START.md` and `END.md` (inclusive).
5. Hard limit: **3 hours** between these two commits. Missing either file leads to rejection.

---

## 5. Deliverables within 3 hours

* **Backend** on `http://localhost:8000`

  * JWT auth: register, login, me.
  * Task CRUD with minimal validation.
  * AI summaries: day and week (Gemini or mock).
  * WebSocket `/ws/activity` that reports activity counts (see §2).
  * Health endpoint `/api/health`.
* **Frontend** on `http://localhost:5173`

  * Login view and protected area.
  * Tasks view (list, create, delete; update status optional).
  * Summary panel (day and week).
  * Live activity widget that sends pings and renders responses.
* **Docs**: concise run steps and any assumptions in `README` or `Notes.md`.
* **No secrets in Git history**. Use environment variables only.

---

## 6. Functional scope

### 6.1 Authentication (JWT)

* Endpoints:

  * `POST /api/auth/register` → `{email, password}`
  * `POST /api/auth/login` → `{access_token, expires_in}`
  * `GET  /api/auth/me` → `{id, email, created_at}`
* Hash with `passlib[bcrypt]`; sign JWT with `python-jose`.

### 6.2 Tasks

* Model: `title`, `description?`, `priority ∈ {low, medium, high}`, `status ∈ {todo, in_progress, done}`, `due_date?`, `tags[]`.
* Endpoints:

  * `GET  /api/tasks` with optional `status`, `q`
  * `POST /api/tasks`
  * `PATCH /api/tasks/{id}`
  * `DELETE /api/tasks/{id}`

### 6.3 AI summaries

* `POST /api/ai/summary/day?date=YYYY-MM-DD` → `{text, model, tokens_used?}`
* `POST /api/ai/summary/week?start=YYYY-MM-DD` → `{text, model, tokens_used?}`
* Summaries reflect deadlines, priorities, and carry-over.
* If `GEMINI_API_KEY` is absent, return a deterministic **mock** summary and set `model: "mock"`.

### 6.4 WebSocket live activity

* `GET /ws/activity`
* Client sends a short message (e.g., “ping”) every 5 seconds. Server responds with counts as in §2.

### 6.5 Health

* `GET /api/health` → `{status, uptime_sec, last_job_at}`

---

## 7. Non-functional requirements

* **Security**: hashed passwords; signed JWT; CORS allow-list; reject empty or oversize inputs; no secrets in source.
* **Reliability**: structured error shape:

  ```json
  { "error": { "code": "string", "message": "string", "details": {} } }
  ```
* **Observability**: log request id and user id where applicable.
* **Time zones**: default to `UTC` unless stated in `.env`.

---

## 8. Technology constraints

* **Backend**: FastAPI, `httpx`, `passlib[bcrypt]`, `python-jose`, `pydantic`.
* **Frontend**: React, Vite, minimal CSS (starter provides a simple stylesheet).
* **Data**: in-memory store is acceptable for this exercise.
* **AI**: `google-generativeai` when `GEMINI_API_KEY` exists; otherwise mock mode.

---

## 9. Local setup

### 9.1 Prerequisites

* Python 3.10+
* Node 18+
* Git

### 9.2 Environment variables

Create `.env` at repo root (or `backend/.env`) based on `.env.example`:

```env
APP_ENV=dev
APP_PORT=8000
JWT_SECRET=change_me
JWT_EXPIRE_MIN=30
CORS_ORIGINS=http://localhost:5173

TIMEZONE=UTC
GEMINI_API_KEY=            # leave empty to use mock provider
GEMINI_MODEL=gemini-1.5-flash
RATE_LIMIT_PER_MIN=20
```

### 9.3 Run commands

**Backend**

```bash
cd backend
python -m venv .venv
. .venv/bin/activate   # Windows: .\.venv\Scripts\activate
pip install -e .
uvicorn app.main:app --reload --port 8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

---

## 10. API contract (minimum)

* `POST /api/auth/register` → `201`
* `POST /api/auth/login` → `{access_token, expires_in}`
* `GET  /api/auth/me` → `{id, email, created_at}`
* `GET  /api/tasks` → list with optional `status`, `q`
* `POST /api/tasks` → create
* `PATCH /api/tasks/{id}` → update
* `DELETE /api/tasks/{id}` → delete
* `POST /api/ai/summary/day?date=...` → `{text, model, tokens_used?}`
* `POST /api/ai/summary/week?start=...` → `{text, model, tokens_used?}`
* `GET  /api/health` → `{status, uptime_sec, last_job_at}`
* `GET  /ws/activity` → see §2

---

## 11. CI guidance (optional bonus)

* The repository does not include `.github/workflows/ci.yml`.
* You may add the minimal workflow from §3.2 to earn rubric credit.
* Keep the pipeline green. Avoid heavy dependencies.

---

## 12. Prohibited actions

* Hardcoding any API key or token.
* Working outside the `START.md` → `END.md` window.

---

## 13. Submission checklist

* `START.md` and `END.md` present and ≤ 3 hours apart.
* Backend and frontend run locally with the steps in §9.
* JWT auth works; at least one protected endpoint verified.
* Tasks CRUD works.
* AI day/week endpoints return text (mock or Gemini).
* WebSocket widget shows server responses.
* Short notes in `README` or `Notes.md` describing assumptions and trade-offs.
* Optional: `.gitignore` and CI workflow added as described in §3.

---

## 14. Evaluation snapshot

* Auth and tasks correctness.
* AI summaries quality and safe fallback.
* WebSocket stability and message format.
* Security basics and secret handling.
* Code organization and clarity.
* Run-ability and documentation.
* Optional: CI present and green.
