from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from datetime import date
from .auth import verify_token, USERS
from .tasks import TASKS

router = APIRouter(tags=["ws"])

ACTIVE_CLIENTS: Set[WebSocket] = set()

def _counts_for(user_email: str):
    today = date.today()
    if user_email not in TASKS:
        return {"open": 0, "due_today": 0, "overdue": 0}
    
    items = TASKS[user_email].values()
    open_cnt = sum(1 for t in items if t["status"] != "done")
    due_today = sum(1 for t in items if t.get("due_date") == today)
    overdue = sum(1 for t in items if t.get("due_date") and t["due_date"] < today and t["status"] != "done")
    return {"open": open_cnt, "due_today": due_today, "overdue": overdue}

@router.websocket("/ws/activity")
async def activity_socket(ws: WebSocket, token: str = Query(...)):
    # very small auth layer for WS: token in query
    try:
        email = verify_token(token)
    except Exception:
        await ws.accept()
        await ws.send_json({"error": {"code": "unauthorized", "message": "invalid_token", "details": {}}})
        await ws.close()
        return

    if email not in USERS:
        await ws.accept()
        await ws.send_json({"error": {"code": "unauthorized", "message": "user_not_found", "details": {}}})
        await ws.close()
        return

    await ws.accept()
    ACTIVE_CLIENTS.add(ws)
    try:
        while True:
            data = _counts_for(email)
            data["clients"] = len(ACTIVE_CLIENTS)
            await ws.send_json(data)
            await ws.receive_text()  # simple ping-pong; client may ignore and timeout every 5s
    except WebSocketDisconnect:
        pass
    except Exception:
        # ignore errors to keep skeleton simple
        try:
            await ws.close()
        except Exception:
            pass
    finally:
        ACTIVE_CLIENTS.discard(ws)
