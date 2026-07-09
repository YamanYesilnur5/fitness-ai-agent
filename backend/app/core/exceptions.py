"""Exceptions infrastructure module for the Fitness AI Agent.

This module defines the application's base exceptions hierarchy and exception
handlers mapping custom exceptions to structured, consistent API responses.
"""

import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.responses import ErrorDetail, ErrorResponse

logger = logging.getLogger("app.exceptions")


class AppException(Exception):
    """Base exception class for all custom application errors.

    All custom domain and infrastructure exceptions must inherit from this class.
    """

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        code: str = "INTERNAL_SERVER_ERROR",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class NotFoundException(AppException):
    """Exception raised when a requested resource is not found."""

    def __init__(self, message: str = "Resource not found", code: str = "NOT_FOUND") -> None:
        super().__init__(message, status.HTTP_404_NOT_FOUND, code)


class ValidationException(AppException):
    """Exception raised when data validation fails."""

    def __init__(self, message: str = "Validation failed", code: str = "VALIDATION_ERROR") -> None:
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_ENTITY, code)


class AuthenticationException(AppException):
    """Exception raised when authentication fails."""

    def __init__(self, message: str = "Not authenticated", code: str = "UNAUTHENTICATED") -> None:
        super().__init__(message, status.HTTP_401_UNAUTHORIZED, code)


class AuthorizationException(AppException):
    """Exception raised when authorization/permissions check fails."""

    def __init__(self, message: str = "Not authorized", code: str = "UNAUTHORIZED") -> None:
        super().__init__(message, status.HTTP_403_FORBIDDEN, code)


class ConflictException(AppException):
    """Exception raised when a conflict with the current state of the resource is detected."""

    def __init__(self, message: str = "Conflict occurred", code: str = "CONFLICT") -> None:
        super().__init__(message, status.HTTP_409_CONFLICT, code)


class BusinessRuleException(AppException):
    """Exception raised when a business rule or domain constraint is violated."""

    def __init__(
        self, message: str = "Business rule violation", code: str = "BUSINESS_RULE_VIOLATION"
    ) -> None:
        super().__init__(message, status.HTTP_400_BAD_REQUEST, code)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Exception handler for custom application exceptions."""
    if exc.status_code >= 500:
        logger.error(
            f"AppException {exc.code} (HTTP {exc.status_code}): {exc.message}", exc_info=exc
        )
    else:
        logger.warning(f"AppException {exc.code} (HTTP {exc.status_code}): {exc.message}")

    error_response = ErrorResponse(
        error=ErrorDetail(
            code=exc.code,
            message=exc.message,
        )
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump(),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Exception handler for FastAPI RequestValidationError.

    Ensures validation errors conform to the standard ErrorResponse structure.
    """
    logger.warning(f"Request validation failed: {exc}")

    # Format structural error details
    details = exc.errors()

    error_response = ErrorResponse(
        error=ErrorDetail(
            code="VALIDATION_ERROR",
            message="Input validation failed.",
            details=details,
        )
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.model_dump(),
    )


async def unexpected_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global catch-all exception handler for unexpected/unhandled exceptions."""
    logger.exception("An unhandled exception occurred:")

    error_response = ErrorResponse(
        error=ErrorDetail(
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected error occurred. Please try again later.",
        )
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register custom exception handlers to the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """
    app.add_exception_handler(AppException, app_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unexpected_exception_handler)
