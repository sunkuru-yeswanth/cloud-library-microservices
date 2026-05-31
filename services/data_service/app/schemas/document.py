"""
JSON Document Schemas - Request/Response validation
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    """
    Schema for storing a new JSON document.
    
    The 'data' field accepts ANY valid JSON structure:
    - Objects: {"key": "value"}
    - Arrays: [1, 2, 3]
    - Nested: {"users": [{"name": "John"}]}
    """
    document_key: str = Field(
        ..., min_length=1, max_length=255,
        example="user-preferences-001",
        description="Unique identifier for this document (like a filename)",
    )
    data: Any = Field(
        ...,
        example={"theme": "dark", "language": "en", "notifications": True},
        description="Any valid JSON data to store",
    )
    description: Optional[str] = Field(None, example="User preferences for John")
    category: Optional[str] = Field(None, max_length=100, example="preferences")


class DocumentUpdate(BaseModel):
    """Schema for updating an existing document."""
    data: Optional[Any] = None
    description: Optional[str] = None
    category: Optional[str] = None


class DocumentResponse(BaseModel):
    """Schema for document data in responses."""
    id: int
    document_key: str
    data: Any
    description: Optional[str]
    category: Optional[str]
    version: int
    created_by: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Schema for listing documents (without full data for efficiency)."""
    id: int
    document_key: str
    description: Optional[str]
    category: Optional[str]
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
