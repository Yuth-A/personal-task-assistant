import json

from openai import OpenAI

from app.config import settings


def _client() -> tuple[OpenAI, str]:
    if settings.llm_provider.lower() == "ollama":
        return (
            OpenAI(base_url=settings.ollama_base_url, api_key="ollama"),
            settings.ollama_model,
        )
    return (
        OpenAI(api_key=settings.openai_api_key),
        settings.openai_model,
    )


def classify_task(title: str, description: str | None = None) -> dict[str, str]:
    if settings.llm_provider.lower() == "openai" and not settings.openai_api_key:
        return {"priority": "medium", "status": "open", "waiting_for": ""}

    client, model = _client()
    prompt = {
        "task": title,
        "description": description or "",
        "instruction": (
            "Classify this task for a presales/sales personal assistant. "
            "Return JSON only with priority low|medium|high|urgent, "
            "status open|waiting|in_progress, and waiting_for if any."
        ),
    }
    response = client.chat.completions.create(
        model=model,
        temperature=0.1,
        messages=[
            {"role": "system", "content": "You are a precise task triage assistant. Return valid JSON only."},
            {"role": "user", "content": json.dumps(prompt)},
        ],
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content or "{}"
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"priority": "medium", "status": "open", "waiting_for": ""}


def summarize_tasks(tasks: list[dict], summary_type: str) -> str:
    if settings.llm_provider.lower() == "openai" and not settings.openai_api_key:
        if not tasks:
            return "ยังไม่พบงานที่ต้องทำวันนี้ครับ"
        lines = ["สรุปงานวันนี้"]
        for task in tasks:
            due = task.get("due_date") or "ไม่ระบุ due date"
            owner = task.get("owner") or "ไม่ระบุ owner"
            lines.append(f"- {task.get('title')} | owner: {owner} | due: {due}")
        return "\n".join(lines)

    client, model = _client()
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a concise personal chief-of-staff assistant. "
                    "Reply in Thai. Focus on tasks due today, overdue items, blockers, and who to follow up."
                ),
            },
            {
                "role": "user",
                "content": json.dumps({"summary_type": summary_type, "tasks": tasks}, ensure_ascii=False),
            },
        ],
    )
    return response.choices[0].message.content or "ไม่พบข้อมูลงาน"
