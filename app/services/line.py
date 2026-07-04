import base64
import hashlib
import hmac

import httpx
from fastapi import HTTPException, Request, status

from app.config import settings


LINE_API_BASE = "https://api.line.me/v2/bot/message"


async def verify_line_signature(request: Request, body: bytes) -> None:
    if not settings.line_channel_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="LINE_CHANNEL_SECRET is not configured",
        )

    signature = request.headers.get("x-line-signature")
    digest = hmac.new(
        settings.line_channel_secret.encode("utf-8"),
        body,
        hashlib.sha256,
    ).digest()
    expected = base64.b64encode(digest).decode("utf-8")

    if not signature or not hmac.compare_digest(signature, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid LINE signature")


async def reply_text(reply_token: str, text: str) -> None:
    if not settings.line_channel_access_token:
        return

    headers = {
        "Authorization": f"Bearer {settings.line_channel_access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "replyToken": reply_token,
        "messages": [{"type": "text", "text": text[:5000]}],
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(f"{LINE_API_BASE}/reply", headers=headers, json=payload)
        response.raise_for_status()


async def push_text(to: str, text: str) -> None:
    if not settings.line_channel_access_token:
        return

    headers = {
        "Authorization": f"Bearer {settings.line_channel_access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "to": to,
        "messages": [{"type": "text", "text": text[:5000]}],
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(f"{LINE_API_BASE}/push", headers=headers, json=payload)
        response.raise_for_status()
