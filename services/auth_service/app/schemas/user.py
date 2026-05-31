"""
User Schemas - Request/Response Data Validation
=================================================
Pydantic schemas validate data coming in (requests) and going out (responses).

BEGINNER EXPLANATION:
- Schemas are like forms: they define what fields are required and their types
- If someone sends wrong data, Pydantic rejects it automatically
- This prevents bugs and security issues
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


# ══════════════════════════════════════════════════════════════════════════════
# REQUEST SCHEMAS (What the client sends TO us)
# ══════════════════════════════════════════════════════════════════════════════

class UserRegister(BaseModel):
    """Schema for user registration."""
    email: EmailStr = Field(..., example="john@example.com")
    username: str = Field(..., min_length=3, max_length=50, example="john_doe")
    password: str = Field(..., min_length=8, max_length=100, example="SecurePass123!")
    full_name: Optional[str] = Field(None, max_length=200, example="John Doe")


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., example="SecurePass123!")


class UserRoleUpdate(BaseModel):
    """Schema for updating a user's role (admin only)."""
    user_id: int = Field(..., example=1)
    new_role: UserRole = Field(..., example="librarian")


class TokenRefresh(BaseModel):
    """Schema for refreshing an access token."""
    refresh_token: str


# ══════════════════════════════════════════════════════════════════════════════
# RESPONSE SCHEMAS (What we send BACK to the client)
# ══════════════════════════════════════════════════════════════════════════════

class UserResponse(BaseModel):
    """Schema for user data in responses (never includes password!)."""
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True  # Allows reading from SQLAlchemy model


class TokenResponse(BaseModel):
    """Schema for login/register response with tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds until access token expires
    user: UserResponse


class TokenVerifyResponse(BaseModel):
    """Schema returned when verifying a token."""
    user_id: int
    email: str
    username: str
    role: str
    is_active: bool
