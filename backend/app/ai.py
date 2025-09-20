from datetime import date, timedelta
from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from .auth import current_user
from .tasks import TASKS
from . import settings

router = APIRouter(prefix="/api/ai", tags=["ai"])

class SummaryOut(BaseModel):
    text: str
    model: str
    tokens_used: int | None = None

def _collect(user_email: str, start: date, end: date) -> List[Dict]:
    if user_email not in TASKS:
        return []
    items = list(TASKS[user_email].values())
    return [t for t in items if t.get("due_date") and start <= t["due_date"] <= end]

def _mock_summary(tasks: List[Dict], period: str) -> str:
    if not tasks:
        return f"No tasks in this {period}. Plan essentials and remove blockers."
    lines = [f"{len(tasks)} tasks in this {period}:"]
    for t in tasks[:8]:
        lines.append(f"- [{t['status']}] {t['title']} (priority {t['priority']})")
    lines.append("Plan: focus on high priority, finish carry-over, then medium.")
    return "\n".join(lines)

def _prompt(tasks: List[Dict], period: str) -> str:
    bullet = "\n".join(
        f"- title: {t['title']}; status: {t['status']}; priority: {t['priority']}; due: {t.get('due_date')}"
        for t in tasks[:20]
    )
    return (
        f"Summarize tasks for the {period}. Return a short plan under 180 words. "
        f"Emphasize deadlines, priority, and carry-over.\nTasks:\n{bullet}"
    )

def _call_gemini(prompt: str) -> tuple[str, int | None]:
    if not settings.settings.gemini_api_key:
        return _mock_summary([], "period"), None
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.settings.gemini_api_key)
        model = genai.GenerativeModel(settings.settings.settings.gemini_model)
        resp = model.generate_content(prompt)
        text = resp.text or "(empty)"
        return text, None
    except Exception:
        return "(provider error) " + _mock_summary([], "period"), None

@router.post("/summary/day", response_model=SummaryOut)
def summary_day(date_str: str = Query(..., alias="date"), user=Depends(current_user)):
    try:
        d = date.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="bad_date")
    tasks = _collect(user["email"], d, d)
    if not settings.settings.gemini_api_key:
        return {"text": _mock_summary(tasks, "day"), "model": "mock", "tokens_used": None}
    text, tok = _call_gemini(_prompt(tasks, "day"))
    return {"text": text, "model": settings.settings.gemini_model if settings.settings.gemini_api_key else "mock", "tokens_used": tok}

@router.post("/summary/week", response_model=SummaryOut)
def summary_week(start: str = Query(...), user=Depends(current_user)):
    try:
        s = date.fromisoformat(start)
    except ValueError:
        raise HTTPException(status_code=400, detail="bad_date")
    e = s + timedelta(days=6)
    tasks = _collect(user["email"], s, e)
    if not settings.settings.gemini_api_key:
        return {"text": _mock_summary(tasks, "week"), "model": "mock", "tokens_used": None}
    text, tok = _call_gemini(_prompt(tasks, "week"))
    return {"text": text, "model": settings.settings.gemini_model if settings.settings.gemini_api_key else "mock", "tokens_used": tok}
