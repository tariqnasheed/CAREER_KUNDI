"""Database initialization script."""

import asyncio
import logging
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.database import Base, async_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_extensions() -> None:
    """Create required PostgreSQL extensions."""
    async with async_engine.begin() as conn:
        logger.info("Creating extensions...")
        await conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
        await conn.execute(text('CREATE EXTENSION IF NOT EXISTS "pg_trgm"'))
        await conn.commit()


async def create_tables() -> None:
    """Create all database tables."""
    async with async_engine.begin() as conn:
        logger.info("Creating tables...")
        await conn.run_sync(Base.metadata.create_all)


async def verify_connection() -> None:
    """Verify database connectivity."""
    try:
        async with async_engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
            logger.info("Database connection verified successfully")
    except Exception as exc:
        logger.error(f"Database connection failed: {exc}")
        sys.exit(1)


async def init_database() -> None:
    """Initialize the complete database."""
    logger.info(f"Initializing database: {settings.async_database_url}")
    
    await verify_connection()
    await create_extensions()
    await create_tables()
    
    logger.info("Database initialization complete")


if __name__ == "__main__":
    asyncio.run(init_database())
