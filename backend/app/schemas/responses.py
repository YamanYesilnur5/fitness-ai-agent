from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for health status endpoint response."""

    status: str = Field(default="healthy", description="Status of the application")


class VersionResponse(BaseModel):
    """Schema for version metadata endpoint response."""

    app_name: str = Field(..., description="The name of the application")
    app_version: str = Field(..., description="The version of the application")
    environment: str = Field(..., description="The deployment environment")


class ErrorDetail(BaseModel):
    """Structured details of an application error."""

    code: str = Field(..., description="Application-specific error code")
    message: str = Field(..., description="Human-readable description of the error")
    details: Any = Field(default=None, description="Optional structural details about the error")


class ErrorResponse(BaseModel):
    """Global wrapper for error responses."""

    error: ErrorDetail = Field(..., description="Error detail wrapper")
