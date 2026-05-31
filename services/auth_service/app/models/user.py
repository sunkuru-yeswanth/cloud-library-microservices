"""
User Model - Database Table Definition
========================================
This file defines how the 'users' table looks in PostgreSQL.

BEGINNER EXPLANATION:
- Each class = one table in the database
- Each attribute = one column in that table
- SQLAlchemy maps Python objects to database rows
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
import enum

from app.database import Base


class UserRole(str, enum.Enum):
    """
    IAM Roles - Define what each user can do.
    
    Think of it like access badges in a building:
    - ADMIN: Master key - can access everything
    - LIBRARIAN: Can manage books and users
    - MEMBER: Can only borrow/return books
    - VIEWER: Can only view the catalog (read-only)
    """
    ADMIN = "admin"
    LIBRARIAN = "librarian"
    MEMBER = "member"
    VIEWER = "viewer"


class User(Base):
    """
    User table in the database.
    
    Each row represents one registered user.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=True)
    
    # IAM Role - determines permissions
    role = Column(
        Enum(UserRole),
        default=UserRole.MEMBER,
        nullable=False,
    )
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
