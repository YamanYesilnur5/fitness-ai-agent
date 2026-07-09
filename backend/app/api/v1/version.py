from fastapi import APIRouter

from app.dependencies.core import SettingsDep
from app.schemas.responses import VersionResponse

router = APIRouter()


@router.get("/version", response_model=VersionResponse)
def get_version(settings: SettingsDep) -> VersionResponse:
    """Retrieve the application version metadata.

    Returns the application name, version, and the active deployment environment.
    """
    return VersionResponse(
        app_name=settings.app_name,
        app_version=settings.app_version,
        environment=settings.environment,
    )
