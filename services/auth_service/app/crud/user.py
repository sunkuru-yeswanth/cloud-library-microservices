"""
User CRUD Operations
=====================
Database operations for the User model.

CRUD = Create, Read, Update, Delete
These are the 4 basic database operations.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.security.password import hash_password


def create_user(
    db: Session,
    email: str,
    username: str,
    password: str,
    full_name: Optional[str] = None,
    role: UserRole = UserRole.MEMBER,
) -> User:
    """
    Create a new user in the database.
    
    Steps:
    1. Hash the password (never store plain text!)
    2. Create User object
    3. Add to database session
    4. Commit (save permanently)
    5. Refresh (get the auto-generated ID)
    """
    hashed_pw = hash_password(password)
    
    db_user = User(
        email=email,
        username=username,
        hashed_password=hashed_pw,
        full_name=full_name,
        role=role,
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Find a user by their email address."""
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Find a user by their username."""
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Find a user by their ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    """Get all users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def update_user_role(db: Session, user_id: int, new_role: UserRole) -> Optional[User]:
    """Update a user's IAM role (admin only operation)."""
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.role = new_role
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user


def update_last_login(db: Session, user_id: int) -> None:
    """Record when a user last logged in."""
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.last_login = datetime.utcnow()
        db.commit()


def deactivate_user(db: Session, user_id: int) -> Optional[User]:
    """Deactivate a user account (soft delete)."""
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.is_active = False
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user
