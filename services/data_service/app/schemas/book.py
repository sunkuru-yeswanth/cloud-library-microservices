"""
Book Schemas - Request/Response validation
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    """Schema for creating a new book."""
    title: str = Field(..., min_length=1, max_length=300, example="Clean Code")
    author: str = Field(..., min_length=1, max_length=200, example="Robert C. Martin")
    isbn: Optional[str] = Field(None, max_length=13, example="9780132350884")
    description: Optional[str] = Field(None, example="A handbook of agile software craftsmanship")
    category: Optional[str] = Field(None, max_length=100, example="Software Engineering")
    published_year: Optional[int] = Field(None, ge=1000, le=2030, example=2008)
    pages: Optional[int] = Field(None, ge=1, example=464)
    rating: Optional[float] = Field(None, ge=0, le=5, example=4.5)
    available_copies: int = Field(1, ge=0, example=3)


class BookUpdate(BaseModel):
    """Schema for updating an existing book (all fields optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=300)
    author: Optional[str] = Field(None, min_length=1, max_length=200)
    isbn: Optional[str] = Field(None, max_length=13)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)
    published_year: Optional[int] = Field(None, ge=1000, le=2030)
    pages: Optional[int] = Field(None, ge=1)
    rating: Optional[float] = Field(None, ge=0, le=5)
    available_copies: Optional[int] = Field(None, ge=0)


class BookResponse(BaseModel):
    """Schema for book data in responses."""
    id: int
    title: str
    author: str
    isbn: Optional[str]
    description: Optional[str]
    category: Optional[str]
    published_year: Optional[int]
    pages: Optional[int]
    rating: Optional[float]
    available_copies: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
