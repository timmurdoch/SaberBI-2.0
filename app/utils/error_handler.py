"""
Error handling and sanitization utilities.
Prevents sensitive information exposure in error responses.
"""
import logging
import traceback
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from config.settings import settings

logger = logging.getLogger(__name__)


class ErrorResponse:
    """Standardized error response format."""

    def __init__(
        self,
        code: str,
        message: str,
        details: Optional[list] = None,
        request_id: Optional[str] = None
    ):
        self.code = code
        self.message = message
        self.details = details or []
        self.request_id = request_id
        self.timestamp = datetime.utcnow().isoformat() + 'Z'

    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary for JSON response."""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
                "request_id": self.request_id,
                "timestamp": self.timestamp
            }
        }


def sanitize_error_message(error: Exception) -> str:
    """
    Sanitize error messages to prevent information disclosure.

    In production:
    - Database errors: Generic message
    - Authentication errors: Generic message
    - File/path errors: Remove paths
    - All others: Generic internal error message

    In development:
    - Return full error message for debugging
    """
    if settings.DEBUG:
        return str(error)

    # Generic messages for production
    error_type = type(error).__name__

    if "Database" in error_type or "SQL" in error_type:
        return "Database operation failed"

    if "Auth" in error_type or "Credential" in error_type:
        return "Authentication failed"

    if "File" in error_type or "Path" in error_type:
        return "File operation failed"

    return "An internal error occurred"


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for all unhandled exceptions.
    Logs full error details server-side and returns sanitized error to client.
    """
    # Log full error details server-side
    logger.error(
        f"Unhandled exception: {type(exc).__name__}: {str(exc)}",
        exc_info=True
    )

    # Log request details for debugging
    logger.error(
        f"Request: {request.method} {request.url.path} "
        f"from {request.client.host if request.client else 'unknown'}"
    )

    # Generate request ID for tracking
    request_id = getattr(request.state, 'request_id', 'unknown')

    # Create sanitized error response
    if isinstance(exc, HTTPException):
        error_response = ErrorResponse(
            code=f"HTTP_{exc.status_code}",
            message=exc.detail if settings.DEBUG else sanitize_error_message(exc),
            request_id=request_id
        )
        status_code = exc.status_code
    else:
        error_response = ErrorResponse(
            code="INTERNAL_ERROR",
            message=sanitize_error_message(exc),
            request_id=request_id
        )
        status_code = 500

    return JSONResponse(
        status_code=status_code,
        content=error_response.to_dict()
    )


def validation_error_response(errors: list) -> Dict[str, Any]:
    """
    Format Pydantic validation errors for response.
    These are safe to expose as they help users correct input.
    """
    details = []
    for error in errors:
        details.append({
            "field": ".".join(str(loc) for loc in error.get("loc", [])),
            "message": error.get("msg", "Validation failed"),
            "type": error.get("type", "unknown")
        })

    return ErrorResponse(
        code="VALIDATION_ERROR",
        message="Request validation failed",
        details=details
    ).to_dict()
