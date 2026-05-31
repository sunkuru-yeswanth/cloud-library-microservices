"""
Books Routes - CRUD API Endpoints
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.crud.book import create_book, get_book, get_books, update_book, delete_book


router = APIRouter()


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def add_book(book_data: BookCreate, db: Session = Depends(get_db)):
    """
    Add a new book to the catalog.
    
    Required fields: title, author
    Optional: isbn, description, category, published_year, pages, rating
    """
    new_book = create_book(db, book_data)
    return new_book


@router.get("/", response_model=list[BookResponse])
def list_books(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=100, description="Max records to return"),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search in title/author"),
):
    """
    List all books with optional filtering.
    
    Supports:
    - Pagination (skip/limit)
    - Category filter
    - Text search (title and author)
    """
    return get_books(db, skip=skip, limit=limit, category=category, search=search)


@router.get("/{book_id}", response_model=BookResponse)
def get_single_book(book_id: int, db: Session = Depends(get_db)):
    """Get a single book by its ID."""
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@router.put("/{book_id}", response_model=BookResponse)
def modify_book(book_id: int, book_data: BookUpdate, db: Session = Depends(get_db)):
    """Update an existing book's details."""
    updated = update_book(db, book_id, book_data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return updated


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_book(book_id: int, db: Session = Depends(get_db)):
    """Delete a book from the catalog."""
    success = delete_book(db, book_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
