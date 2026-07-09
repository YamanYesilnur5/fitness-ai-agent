import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger("app.lifespan")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown lifecycles.

    Currently logs startup and shutdown events. Designed to initialize
    and cleanly release system resources (e.g., database connection pools,
    Redis clients, LLM providers, telemetry) in the future.

    Args:
        app: The FastAPI application instance.
    """
    logger.info("Initializing Fitness AI Agent application startup resources...")
    # Future startup resources go here
    # e.g., app.state.db = await init_db()

    yield

    logger.info("Releasing Fitness AI Agent application shutdown resources...")
    # Future shutdown resources go here
    # e.g., await app.state.db.close()
