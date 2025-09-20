from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from datetime import datetime
from . import settings
from .auth import router as auth_router
from .tasks import router as tasks_router
from .ai import router as ai_router
from .ws import router as ws_router

app = FastAPI(title="AI ToDo – Machine Test")

# simple health/housekeeping state
STARTED_AT_UTC: datetime | None = None
LAST_JOB_AT_UTC: datetime | None = None
JOBS_RAN: int = 0

@app.on_event("startup")
async def on_startup():
    global STARTED_AT_UTC
    STARTED_AT_UTC = datetime.utcnow()
    asyncio.create_task(_housekeeper())

async def _housekeeper():
    global LAST_JOB_AT_UTC, JOBS_RAN
    while True:
        await asyncio.sleep(60)
        LAST_JOB_AT_UTC = datetime.utcnow()
        JOBS_RAN += 1

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000", "null"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# routes
app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(ai_router)
app.include_router(ws_router)

@app.get("/api/health")
def health():
    now = datetime.utcnow()
    uptime_sec = int((now - (STARTED_AT_UTC or now)).total_seconds())
    last_job = LAST_JOB_AT_UTC.isoformat() + "Z" if LAST_JOB_AT_UTC else None
    return {"status": "ok", "uptime_sec": uptime_sec, "last_job_at": last_job}
