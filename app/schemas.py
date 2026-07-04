from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models import TaskPriority, TaskStatus


class InboundTask(BaseModel):
    source: str = Field(examples=["wisible"])
    external_id: str | None = None
    title: str
    description: str | None = None
    owner: str | None = None
    customer: str | None = None
    due_date: date | None = None
    waiting_for: str | None = None
    source_url: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class WisibleEvent(BaseModel):
    event_id: str
    event_type: str
    occurred_at: datetime | None = None
    deal_id: str | None = None
    lead_id: str | None = None
    customer_name: str | None = None
    deal_name: str | None = None
    deal_stage: str | None = None
    deal_value: float | None = None
    owner_name: str | None = None
    owner_email: str | None = None
    due_date: date | None = None
    last_activity_at: datetime | None = None
    activity_summary: str | None = None
    source_url: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class TaskOut(BaseModel):
    id: int
    source: str
    external_id: str | None
    title: str
    description: str | None
    owner: str | None
    customer: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: date | None
    waiting_for: str | None
    source_url: str | None

    model_config = {"from_attributes": True}


class ChatMessage(BaseModel):
    text: str | None = None
    from_user: str | None = None
    conversation_id: str | None = None


class LinePushMessage(BaseModel):
    to: str
    text: str
