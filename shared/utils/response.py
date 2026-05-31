"""
Shared Response Utilities
=========================
Standard response format for all microservices.
"""

from typing import Any, Optional
from pydantic import BaseModel


class StandardResponse(BaseModel):
    """Standard API response wrapper used across all services."""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None


def success_response(message: str, data: Any = None) -> dict:
    """Create a standardized success response."""
    return {
        "success": True,
        "message": message,
        "data": data,
        "error": None,
    }


def error_response(message: str, error: str = None) -> dict:
    """Create a standardized error response."""
    return {
        "success": False,
        "message": message,
        "data": None,
        "error": error,
    }
