"""
JSON Document CRUD Operations
===============================
Store, retrieve, update, and delete JSON documents in PostgreSQL.
"""

from typing import Optional
from sqlalchemy.orm import Session

from app.models.document import JsonDocument
from app.schemas.document import DocumentCreate, DocumentUpdate


def store_document(db: Session, doc_data: DocumentCreate, user_id: int = None) -> JsonDocument:
    """
    Store a new JSON document.
    
    The 'data' field can contain any valid JSON structure.
    PostgreSQL stores it in JSONB format for efficient querying.
    """
    db_doc = JsonDocument(
        document_key=doc_data.document_key,
        data=doc_data.data,
        description=doc_data.description,
        category=doc_data.category,
        created_by=user_id,
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc


def get_document_by_key(db: Session, document_key: str) -> Optional[JsonDocument]:
    """Retrieve a JSON document by its unique key."""
    return db.query(JsonDocument).filter(JsonDocument.document_key == document_key).first()


def get_document_by_id(db: Session, doc_id: int) -> Optional[JsonDocument]:
    """Retrieve a JSON document by its ID."""
    return db.query(JsonDocument).filter(JsonDocument.id == doc_id).first()


def list_documents(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    category: Optional[str] = None,
) -> list[JsonDocument]:
    """List documents with optional category filter."""
    query = db.query(JsonDocument)
    if category:
        query = query.filter(JsonDocument.category == category)
    return query.offset(skip).limit(limit).all()


def update_document(
    db: Session, document_key: str, doc_data: DocumentUpdate
) -> Optional[JsonDocument]:
    """Update an existing JSON document (increments version)."""
    db_doc = db.query(JsonDocument).filter(
        JsonDocument.document_key == document_key
    ).first()
    
    if not db_doc:
        return None
    
    update_data = doc_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_doc, field, value)
    
    # Increment version on each update
    db_doc.version += 1
    
    db.commit()
    db.refresh(db_doc)
    return db_doc


def delete_document(db: Session, document_key: str) -> bool:
    """Delete a JSON document by key."""
    db_doc = db.query(JsonDocument).filter(
        JsonDocument.document_key == document_key
    ).first()
    if not db_doc:
        return False
    db.delete(db_doc)
    db.commit()
    return True
