"""
File Storage Routes - Upload, Download, Delete files from S3
=============================================================
"""

import os
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Query
from fastapi.responses import StreamingResponse
import io

from app.s3_client import s3_client
from app.config import settings
from app.schemas.file import (
    FileUploadResponse,
    FileListItem,
    PresignedUrlResponse,
)


router = APIRouter()


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(..., description="The file to upload"),
    folder: Optional[str] = Query("uploads", description="S3 folder path"),
):
    """
    Upload a file to AWS S3.
    
    The file will be stored in the configured S3 bucket under the specified folder.
    
    Example:
        POST /files/upload?folder=documents
        Body: (multipart form with file)
    
    Returns the S3 key and public URL of the uploaded file.
    """
    # Validate file size
    content = await file.read()
    max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE_MB}MB",
        )
    
    # Generate unique key
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_filename = file.filename.replace(" ", "_") if file.filename else "unnamed"
    file_key = f"{folder}/{timestamp}_{safe_filename}"
    
    try:
        result = s3_client.upload_file(
            file_content=content,
            file_key=file_key,
            content_type=file.content_type or "application/octet-stream",
            metadata={"original_filename": file.filename or "unknown"},
        )
        return FileUploadResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}",
        )


@router.get("/download/{file_key:path}")
async def download_file(file_key: str):
    """
    Download a file from S3.
    
    The file_key is the path in S3 (e.g., "uploads/20240101_photo.jpg").
    Returns the file as a streaming response.
    """
    try:
        file_data = s3_client.download_file(file_key)
        
        # Get filename from key
        filename = os.path.basename(file_key)
        
        return StreamingResponse(
            io.BytesIO(file_data["content"]),
            media_type=file_data["content_type"],
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Length": str(file_data["size_bytes"]),
            },
        )
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File '{file_key}' not found",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Download failed: {str(e)}",
        )


@router.get("/list", response_model=list[FileListItem])
async def list_files(
    prefix: str = Query("", description="Filter by path prefix"),
    max_results: int = Query(50, ge=1, le=1000),
):
    """
    List files in the S3 bucket.
    
    Use prefix to filter by folder:
    - prefix="" → all files
    - prefix="uploads/" → only files in uploads folder
    - prefix="uploads/2024" → files from 2024
    """
    try:
        files = s3_client.list_files(prefix=prefix, max_keys=max_results)
        return [FileListItem(**f) for f in files]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"List failed: {str(e)}",
        )


@router.get("/presigned-url/{file_key:path}", response_model=PresignedUrlResponse)
async def get_presigned_url(
    file_key: str,
    expires_in: int = Query(3600, ge=60, le=86400, description="URL expiry in seconds"),
):
    """
    Generate a temporary pre-signed URL for a file.
    
    The URL allows anyone to download the file without AWS credentials,
    but it expires after the specified time.
    
    Use cases:
    - Share a file temporarily with someone
    - Allow frontend to download directly from S3
    - Time-limited access to private files
    """
    try:
        url = s3_client.generate_presigned_url(file_key, expiration=expires_in)
        return PresignedUrlResponse(
            key=file_key,
            url=url,
            expires_in_seconds=expires_in,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"URL generation failed: {str(e)}",
        )


@router.delete("/{file_key:path}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(file_key: str):
    """Delete a file from S3."""
    try:
        s3_client.delete_file(file_key)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Delete failed: {str(e)}",
        )
