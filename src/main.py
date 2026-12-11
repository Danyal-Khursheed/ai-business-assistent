from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.v1.routes.conversations import router as conversations_router
from src.core.config import settings
from src.database.session import engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)
app.include_router(conversations_router, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
