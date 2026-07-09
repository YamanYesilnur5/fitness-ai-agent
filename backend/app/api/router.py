from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.version import router as version_router

api_router = APIRouter()

# Register v1 routes under the v1 sub-router
v1_router = APIRouter(prefix="/v1")
v1_router.include_router(health_router)
v1_router.include_router(version_router)

# Include versioned routers in the main api router
api_router.include_router(v1_router)
