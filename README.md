# Personal Task Assistant

Chat-first task assistant for LINE. It receives tasks from CRM/workflow systems such as Wisible, classifies and stores them, then provides daily briefings and end-of-day summaries via LINE Bot.

## MVP Scope

- LINE Bot webhook endpoint
- LINE push message for scheduled summaries
- Inbound task API for Wisible or other systems
- PostgreSQL task storage
- OpenAI API or local Ollama LLM provider
- Morning and evening summary scheduler
- Docker Compose deployment for Ubuntu VPS

## Quick Start

```bash
cp .env.example .env
docker compose up -d --build
curl http://localhost:8080/health
```

## LLM Modes

OpenAI:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-5-mini
```

Local Ollama:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama:11434/v1
OLLAMA_MODEL=llama3.2
```

Then start Ollama with:

```bash
docker compose --profile local-llm up -d --build
docker compose exec ollama ollama pull llama3.2
```

## Wisible Integration Request

Ask Wisible to customize one of these integration methods, in priority order:

1. Webhook push to `POST /api/integrations/wisible/events`
2. REST API access for polling changed records since timestamp
3. Scheduled CSV/Excel export to email or SFTP
4. Notification email parser as a fallback

Preferred method: webhook push, because task updates arrive in near real time and avoid brittle polling.

Required Wisible events:

- New lead created
- Deal created
- Deal stage changed
- Deal inactive or no activity for N days
- Task created
- Task completed
- Note/comment added
- Owner changed

Required fields:

- `event_id`
- `event_type`
- `occurred_at`
- `deal_id`
- `lead_id`
- `customer_name`
- `deal_name`
- `deal_stage`
- `deal_value`
- `owner_name`
- `owner_email`
- `due_date`
- `last_activity_at`
- `activity_summary`
- `source_url`

Authentication:

- Send `X-Integration-Key: <shared-secret>`
- Optional: IP allowlist from Wisible

Example payload:

```json
{
  "event_id": "evt_20260704_001",
  "event_type": "deal_inactive",
  "occurred_at": "2026-07-04T09:00:00+07:00",
  "deal_id": "D-10001",
  "customer_name": "ABC Manufacturing",
  "deal_name": "Corporate Internet over MPLS",
  "deal_stage": "Proposal",
  "deal_value": 250000,
  "owner_name": "Somchai",
  "owner_email": "somchai@example.com",
  "due_date": "2026-07-05",
  "last_activity_at": "2026-06-24T15:30:00+07:00",
  "activity_summary": "No activity for 10 days",
  "source_url": "https://app.wisible.com/deals/D-10001"
}
```

## API

Create task:

```bash
curl -X POST http://localhost:8080/api/tasks/inbound \
  -H "Content-Type: application/json" \
  -H "X-Integration-Key: change-me" \
  -d '{
    "source": "manual",
    "external_id": "task-001",
    "title": "Follow up ABC Manufacturing",
    "description": "Deal inactive for 10 days",
    "owner": "Somchai",
    "customer": "ABC Manufacturing",
    "due_date": "2026-07-05"
  }'
```

Today summary:

```bash
curl http://localhost:8080/api/tasks/today
```

## LINE Bot Setup

Create a LINE Official Account and enable Messaging API in LINE Developers Console.

Configure webhook URL:

```text
https://assistant.example.com/api/chat/line/webhook
```

Set these values in `.env`:

```env
LINE_CHANNEL_SECRET=your_line_channel_secret
LINE_CHANNEL_ACCESS_TOKEN=your_long_lived_channel_access_token
LINE_DEFAULT_TO=target_user_or_group_id
```

How to get `LINE_DEFAULT_TO`:

1. Add the LINE Official Account as a friend, or invite it to a group.
2. Send a text message such as `วันนี้มีงานอะไรบ้าง`.
3. Inspect app logs. The app prints `LINE source: {...}` for each incoming event.
4. Use the `userId` or `groupId` as `LINE_DEFAULT_TO`.

Supported commands:

```text
วันนี้มีงานอะไรบ้าง
สรุปวันนี้
งานไหนค้าง
ต้องตามใครบ้าง
```

Fallback web endpoint for simple desktop shortcut or custom UI:

```text
POST /api/chat/web/messages
```

Test LINE push:

```bash
curl -X POST http://localhost:8080/api/chat/line/push \
  -H "Content-Type: application/json" \
  -H "X-Integration-Key: change-me" \
  -d '{
    "to": "Uxxxxxxxxxxxxxxxx",
    "text": "Personal Task Assistant test message"
  }'
```
