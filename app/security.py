from fastapi import Header, HTTPException, status

from app.config import settings


def verify_integration_key(x_integration_key: str | None = Header(default=None)) -> None:
    if x_integration_key != settings.integration_shared_secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid integration key",
        )
