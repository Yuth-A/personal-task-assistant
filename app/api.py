import json

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import ChatMessage, InboundTask, LinePushMessage, TaskOut, WisibleEvent
from app.security import verify_integration_key
from app.services.llm import summarize_tasks
from app.services.line import push_text, reply_text, verify_line_signature
from app.services.tasks import create_task, create_task_from_wisible_event, list_today_tasks

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/api/tasks/inbound", response_model=TaskOut, dependencies=[Depends(verify_integration_key)])
def inbound_task(payload: InboundTask, db: Session = Depends(get_db)):
    return create_task(db, payload)


@router.post("/api/integrations/wisible/events", response_model=TaskOut, dependencies=[Depends(verify_integration_key)])
def wisible_event(payload: WisibleEvent, db: Session = Depends(get_db)):
    return create_task_from_wisible_event(db, payload)


@router.get("/api/tasks/today", response_model=list[TaskOut])
def today_tasks(db: Session = Depends(get_db)):
    return list_today_tasks(db)


def _answer_chat(text: str, db: Session) -> str:
    normalized = text.strip().lower()
    tasks = [TaskOut.model_validate(task).model_dump(mode="json") for task in list_today_tasks(db)]
    if "สรุป" in normalized or "summary" in normalized:
        return summarize_tasks(tasks, "on_demand")
    if "วันนี้" in normalized or "today" in normalized:
        return summarize_tasks(tasks, "today")
    if "ค้าง" in normalized or "pending" in normalized or "overdue" in normalized:
        return summarize_tasks(tasks, "pending")
    if "ตาม" in normalized or "follow" in normalized:
        return summarize_tasks(tasks, "follow_up")
    return "สั่งได้ เช่น 'วันนี้มีงานอะไรบ้าง', 'สรุปวันนี้', 'งานไหนค้าง', หรือ 'ต้องตามใครบ้าง'"


@router.post("/api/chat/line/webhook")
async def line_webhook(request: Request, db: Session = Depends(get_db)) -> dict[str, str]:
    body = await request.body()
    await verify_line_signature(request, body)
    payload = json.loads(body.decode("utf-8"))

    for event in payload.get("events", []):
        source = event.get("source", {})
        if source:
            print(f"LINE source: {source}", flush=True)

        if event.get("type") != "message":
            continue
        message = event.get("message", {})
        if message.get("type") != "text":
            continue

        text = message.get("text", "")
        reply_token = event.get("replyToken")
        if reply_token:
            await reply_text(reply_token, _answer_chat(text, db))

    return {"status": "ok"}


@router.post("/api/chat/web/messages")
def web_message(payload: ChatMessage, db: Session = Depends(get_db)) -> dict[str, str]:
    return {"type": "message", "text": _answer_chat(payload.text or "", db)}


@router.post("/api/chat/line/push", dependencies=[Depends(verify_integration_key)])
async def line_push(payload: LinePushMessage) -> dict[str, str]:
    await push_text(payload.to, payload.text)
    return {"status": "ok"}
