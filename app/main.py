import uvicorn
from fastapi import FastAPI

from app.api import router
from app.config import settings
from app.db import Base, engine
from app.scheduler import start_scheduler


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)
    app = FastAPI(title=settings.app_name)
    app.include_router(router)
    start_scheduler()
    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port, reload=False)
