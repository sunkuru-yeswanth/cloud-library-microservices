"""
File Storage Schemas
"""

from typing import Any, Optional
from pydantic import BaseModel, Field


class FileUploadResponse(BaseModel):
    """Response after successful file upload."""
    key: str
    bucket: str
    size_bytes: int
    content_type: str
    url: str
    uploaded_at: str


class FileDownloadInfo(BaseModel):
    """File metadata (content is returned as stream)."""
    key: str
    content_type: str
    size_bytes: int
    last_modified: str


class FileListItem(BaseModel):
    """Single file in a listing."""
    key: str
    size_bytes: int
    last_modified: str


class PresignedUrlResponse(BaseModel):
    """Response containing a temporary access URL."""
    key: str
    url: str
    expires_in_seconds: int


class JsonStoreRequest(BaseModel):
    """Request to store JSON data in S3."""
    key: str = Field(..., min_length=1, max_length=255, example="analytics/daily-report-2024")
    data: Any = Field(..., example={"total_users": 150, "active_today": 42})
    metadata: Optional[dict] = Field(None, example={"source": "cron-job"})


class JsonStoreResponse(BaseModel):
    """Response after storing JSON in S3."""
    key: str
    bucket: str
    size_bytes: int
    stored_at: str


class JsonRetrieveResponse(BaseModel):
    """Response when retrieving JSON from S3."""
    key: str
    data: Any
    size_bytes: int
    last_modified: str
