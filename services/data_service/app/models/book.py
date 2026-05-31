"""
Book Model - Database Table
============================
Represents books in the library catalog.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float

from app.database import Base


class Book(Base):
    """Books table - stores catalog information."""
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(300), nullable=False, index=True)
    author = Column(String(200), nullable=False)
    isbn = Column(String(13), unique=True, nullable=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    published_year = Column(Integer, nullable=True)
    pages = Column(Integer, nullable=True)
    rating = Column(Float, nullable=True)
    available_copies = Column(Integer, default=1)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer, nullable=True)  # User ID who added this book

    def __repr__(self):
        return f"<Book(id={self.id}, title={self.title})>"
