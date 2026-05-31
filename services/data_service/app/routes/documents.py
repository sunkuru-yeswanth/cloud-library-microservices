"""
JSON Documents Routes - Store and Retrieve JSON Data
=====================================================
These endpoints let you store any JSON data in PostgreSQL.

USE CASES:
- Store user preferences as JSON
- Save API responses for caching
- Store configuration objects
- Save form submissions with dynamic fields
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentListResponse,
)
from app.crud.document import (
    store_document,
    get_document_by_key,
    get_document_by_id,
    list_documents,
    update_document,
    delete_document,
)


router = APIRouter()


@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def store_json_document(doc_data: DocumentCreate, db: Session = Depends(get_db)):
    """
    Store a new JSON document.
    
    Example request body:
    ```json
    {
        "document_key": "config-app-v1",
        "data": {
            "theme": "dark",
            "features": ["auth", "storage"],
            "max_upload_size_mb": 50
        },
        "description": "Application configuration",
        "category": "config"
    }
    ```
    
    The 'data' field accepts ANY valid JSON.
    """
    # Check if key already exists
    existing = get_document_by_key(db, doc_data.document_key)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Document with key '{doc_data.document_key}' already exists. Use PUT to update.",
        )
    
    return store_document(db, doc_data)


@router.get("/", response_model=list[DocumentListResponse])
def list_json_documents(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    category: Optional[str] = Query(None, description="Filter by category"),
):
    """List all stored JSON documents (metadata only, not full data)."""
    return list_documents(db, skip=skip, limit=limit, category=category)


@router.get("/key/{document_key}", response_model=DocumentResponse)
def get_json_by_key(document_key: str, db: Session = Depends(get_db)):
    """
    Retrieve a JSON document by its unique key.
    
    Returns the full document including the stored JSON data.
    """
    doc = get_document_by_key(db, document_key)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{document_key}' not found",
        )
    return doc


@router.get("/{doc_id}", response_model=DocumentResponse)
def get_json_by_id(doc_id: int, db: Session = Depends(get_db)):
    """Retrieve a JSON document by its numeric ID."""
    doc = get_document_by_id(db, doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return doc


@router.put("/key/{document_key}", response_model=DocumentResponse)
def update_json_document(
    document_key: str, doc_data: DocumentUpdate, db: Session = Depends(get_db)
):
    """
    Update an existing JSON document.
    
    Each update increments the document version number.
    """
    updated = update_document(db, document_key, doc_data)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{document_key}' not found",
        )
    return updated


@router.delete("/key/{document_key}", status_code=status.HTTP_204_NO_CONTENT)
def delete_json_document(document_key: str, db: Session = Depends(get_db)):
    """Delete a JSON document by its key."""
    success = delete_document(db, document_key)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{document_key}' not found",
        )
