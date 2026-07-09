from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config.settings import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.lifespan import lifespan


def create_app() -> FastAPI:
    """Application factory for the Fitness AI Agent backend.

    Configures logging, custom OpenAPI metadata, CORS middleware,
    centralized routing, exception handlers, and the startup/shutdown lifespan.
    """
    # 1. Initialize logging
    setup_logging(settings)

    # 2. Initialize FastAPI app
    app = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        openapi_tags=settings.openapi_tags,
        lifespan=lifespan,
    )

    # 3. Configure CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 4. Register exception handlers
    register_exception_handlers(app)

    # 5. Register central router
    app.include_router(api_router, prefix=settings.api_prefix)

    return app
