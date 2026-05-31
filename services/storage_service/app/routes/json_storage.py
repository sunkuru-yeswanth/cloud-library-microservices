"""
JSON Storage Routes - Store and Retrieve JSON from S3
======================================================
These endpoints store JSON data directly in S3 (not in a database).

WHEN TO USE S3 JSON vs DATABASE JSON:
    
    Use S3 (this service) when:
    - Data is large (megabytes)
    - You don't need complex queries
    - You need cheap long-term storage
    - Data is archived/infrequently accessed
    
    Use Database (data_service) when:
    - Data is small
    - You need to query/search inside the JSON
    - You need transactions
    - Data changes frequently
"""

from typing import Optional
from fastapi import APIRouter, HTTPException, status, Query

from app.s3_client import s3_client
from app.schemas.file import (
    JsonStoreRequest,
    JsonStoreResponse,
    JsonRetrieveResponse,
    FileListItem,
)


router = APIRouter()


@router.post("/store", response_model=JsonStoreResponse, status_code=status.HTTP_201_CREATED)
async def store_json_data(request: JsonStoreRequest):
    """
    Store JSON data in S3.
    
    Example:
    ```json
    {
        "key": "reports/monthly/2024-01",
        "data": {
            "total_borrows": 245,
            "new_members": 12,
            "popular_books": ["Clean Code", "Design Patterns"]
        },
        "metadata": {"generated_by": "analytics-service"}
    }
    ```
    
    The JSON is stored as a .json file in the S3 JSON bucket.
    """
    try:
        result = s3_client.store_json(
            key=request.key,
            data=request.data,
            metadata=request.metadata,
        )
        return JsonStoreResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"JSON storage failed: {str(e)}",
        )


@router.get("/retrieve/{key:path}", response_model=JsonRetrieveResponse)
async def retrieve_json_data(key: str):
    """
    Retrieve JSON data from S3 by key.
    
    Returns the parsed JSON data along with metadata.
    """
    try:
        result = s3_client.retrieve_json(key)
        return JsonRetrieveResponse(**result)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"JSON document '{key}' not found",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"JSON retrieval failed: {str(e)}",
        )


@router.get("/list", response_model=list[FileListItem])
async def list_json_documents(
    prefix: str = Query("", description="Filter by key prefix"),
    max_results: int = Query(50, ge=1, le=1000),
):
    """List all stored JSON documents."""
    try:
        documents = s3_client.list_json_documents(prefix=prefix, max_keys=max_results)
        return [FileListItem(**d) for d in documents]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"List failed: {str(e)}",
        )


@router.delete("/{key:path}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_json_data(key: str):
    """Delete a JSON document from S3."""
    try:
        s3_client.delete_json(key)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Delete failed: {str(e)}",
        )
