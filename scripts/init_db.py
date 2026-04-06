"""Initialize database tables and pgvector extension."""

import asyncio

from sqlalchemy import text

from app.core.database import engine
from app.core.logging import logger
from app.models import Base


async def init_db() -> None:
    """Create all tables and enable pgvector."""
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized successfully")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_db())
