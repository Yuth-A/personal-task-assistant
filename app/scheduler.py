import asyncio

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.db import SessionLocal
from app.schemas import TaskOut
from app.services.llm import summarize_tasks
from app.services.line import push_text
from app.services.tasks import list_today_tasks


def _build_summary(summary_type: str) -> str:
    with SessionLocal() as db:
        tasks = [TaskOut.model_validate(task).model_dump(mode="json") for task in list_today_tasks(db)]
    return summarize_tasks(tasks, summary_type)


def send_morning_brief() -> None:
    text = _build_summary("morning_brief")
    print(text, flush=True)


def send_evening_summary() -> None:
    text = _build_summary("evening_summary")
    print(text, flush=True)


async def _push_morning_brief_to_line() -> None:
    from app.config import settings

    if settings.line_default_to:
        await push_text(settings.line_default_to, _build_summary("morning_brief"))


async def _push_evening_summary_to_line() -> None:
    from app.config import settings

    if settings.line_default_to:
        await push_text(settings.line_default_to, _build_summary("evening_summary"))


def push_morning_brief_to_line() -> None:
    asyncio.run(_push_morning_brief_to_line())


def push_evening_summary_to_line() -> None:
    asyncio.run(_push_evening_summary_to_line())


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=settings.app_timezone)
    scheduler.add_job(push_morning_brief_to_line, CronTrigger(hour=settings.morning_brief_hour, minute=0))
    scheduler.add_job(push_evening_summary_to_line, CronTrigger(hour=settings.evening_summary_hour, minute=30))
    scheduler.start()
    return scheduler
