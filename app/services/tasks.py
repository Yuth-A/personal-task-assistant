from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task, TaskPriority, TaskStatus
from app.schemas import InboundTask, WisibleEvent
from app.services.llm import classify_task


def create_task(db: Session, inbound: InboundTask) -> Task:
    classification = classify_task(inbound.title, inbound.description)
    task = Task(
        source=inbound.source,
        external_id=inbound.external_id,
        title=inbound.title,
        description=inbound.description,
        owner=inbound.owner,
        customer=inbound.customer,
        priority=TaskPriority(classification.get("priority", "medium")),
        status=TaskStatus(classification.get("status", "open")),
        due_date=inbound.due_date,
        waiting_for=inbound.waiting_for or classification.get("waiting_for") or None,
        source_url=inbound.source_url,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def create_task_from_wisible_event(db: Session, event: WisibleEvent) -> Task:
    title = event.deal_name or event.customer_name or event.event_type
    description = " | ".join(
        part
        for part in [
            f"event={event.event_type}",
            f"stage={event.deal_stage}" if event.deal_stage else None,
            event.activity_summary,
        ]
        if part
    )
    inbound = InboundTask(
        source="wisible",
        external_id=event.deal_id or event.lead_id or event.event_id,
        title=title,
        description=description,
        owner=event.owner_name or event.owner_email,
        customer=event.customer_name,
        due_date=event.due_date,
        source_url=event.source_url,
        metadata=event.raw,
    )
    return create_task(db, inbound)


def list_today_tasks(db: Session) -> list[Task]:
    today = date.today()
    stmt = (
        select(Task)
        .where(Task.status != TaskStatus.completed)
        .where((Task.due_date == None) | (Task.due_date <= today))
        .order_by(Task.due_date.asc().nullslast(), Task.priority.desc())
    )
    return list(db.scalars(stmt).all())
