from fastapi import APIRouter

from app.schemas.responses import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Check the health status of the application.

    Returns a simple JSON object indicating the service is healthy.
    """
    return HealthResponse()
