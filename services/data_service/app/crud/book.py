"""
Book CRUD Operations
"""

from typing import Optional
from sqlalchemy.orm import Session

from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate


def create_book(db: Session, book_data: BookCreate, user_id: int = None) -> Book:
    """Create a new book in the catalog."""
    db_book = Book(**book_data.model_dump(), created_by=user_id)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def get_book(db: Session, book_id: int) -> Optional[Book]:
    """Get a single book by ID."""
    return db.query(Book).filter(Book.id == book_id).first()


def get_books(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    category: Optional[str] = None,
    search: Optional[str] = None,
) -> list[Book]:
    """Get books with optional filtering and pagination."""
    query = db.query(Book)
    
    if category:
        query = query.filter(Book.category == category)
    
    if search:
        query = query.filter(
            (Book.title.ilike(f"%{search}%")) |
            (Book.author.ilike(f"%{search}%"))
        )
    
    return query.offset(skip).limit(limit).all()


def update_book(db: Session, book_id: int, book_data: BookUpdate) -> Optional[Book]:
    """Update an existing book."""
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        return None
    
    # Only update fields that were provided
    update_data = book_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_book, field, value)
    
    db.commit()
    db.refresh(db_book)
    return db_book


def delete_book(db: Session, book_id: int) -> bool:
    """Delete a book from the catalog."""
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        return False
    db.delete(db_book)
    db.commit()
    return True
