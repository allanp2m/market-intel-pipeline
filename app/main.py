"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from sqlalchemy import text

from app.api.routes import router
from app.core.config import get_settings
from app.core.database import engine
from app.core.logging import logger
from app.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup and shutdown lifecycle."""
    logger.info("Starting %s", get_settings().app_name)

    # Create tables and enable pgvector extension
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables ready")

    yield

    await engine.dispose()
    logger.info("Shutdown complete")


app = FastAPI(
    title=get_settings().app_name,
    version="1.0.0",
    description="End-to-end financial market intelligence with Medallion Architecture and LLM-powered insights.",
    lifespan=lifespan,
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root() -> dict:
    return {"message": "Financial Market Intelligence Platform", "docs": "/docs"}
