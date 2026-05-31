"""
JSON Document Model - Database Table
======================================
Stores arbitrary JSON data in PostgreSQL.

BEGINNER EXPLANATION:
- Sometimes you need to store flexible data (no fixed structure)
- PostgreSQL has native JSON support (JSONB column type)
- This model lets you store ANY JSON data with metadata
- Think of it like a key-value store inside PostgreSQL

USE CASES:
- Configuration data
- User preferences
- API response caching
- Dynamic form submissions
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
# ┌─────────────────────────────────────────────────────────────────────┐
# │ POSTGRESQL SWITCH: Replace the above import with:                   │
# │                                                                     │
# │ from sqlalchemy import Column, Integer, String, DateTime, Text      │
# │ from sqlalchemy.dialects.postgresql import JSONB                    │
# │                                                                     │
# │ Then change the 'data' column below from:                           │
# │     data = Column(JSON, nullable=False)                             │
# │ To:                                                                 │
# │     data = Column(JSONB, nullable=False)                            │
# │                                                                     │
# │ Why? JSONB is PostgreSQL-specific and provides:                     │
# │   - Faster queries (binary format, supports GIN indexing)           │
# │   - Can query inside JSON: WHERE data->>'name' = 'value'           │
# │   - JSON (generic) works on both SQLite and PostgreSQL              │
# │   - JSONB only works on PostgreSQL but is significantly faster      │
# └─────────────────────────────────────────────────────────────────────┘

from app.database import Base


class JsonDocument(Base):
    """
    JSON Documents table - stores arbitrary JSON data.
    
    Uses PostgreSQL's JSONB type for efficient JSON storage and querying.
    JSONB = Binary JSON (faster queries, supports indexing).
    """
    __tablename__ = "json_documents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Document identifier (like a filename or key)
    document_key = Column(String(255), unique=True, nullable=False, index=True)
    
    # The actual JSON data (stored as JSON - works with SQLite and PostgreSQL)
    data = Column(JSON, nullable=False)
    
    # Metadata
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True, index=True)
    version = Column(Integer, default=1)
    
    # Ownership & timestamps
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<JsonDocument(key={self.document_key}, category={self.category})>"
