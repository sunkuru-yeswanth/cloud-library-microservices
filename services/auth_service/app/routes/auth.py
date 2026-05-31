"""
Authentication Routes
======================
API endpoints for registration, login, token management, and role management.

BEGINNER EXPLANATION:
- Routes are like menu items in a restaurant
- Each route handles a specific action (register, login, etc.)
- Routes validate input, call business logic, and return responses
"""

from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import (
    UserRegister,
    UserLogin,
    UserRoleUpdate,
    TokenRefresh,
    UserResponse,
    TokenResponse,
    TokenVerifyResponse,
)
from app.crud.user import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_all_users,
    update_user_role,
    update_last_login,
)
from app.security.jwt_handler import (
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.security.password import verify_password
from app.security.iam_roles import (
    Permission,
    get_role_permissions,
    check_permission,
)
from app.config import settings


router = APIRouter()
security = HTTPBearer()


# ══════════════════════════════════════════════════════════════════════════════
# REGISTRATION
# ══════════════════════════════════════════════════════════════════════════════

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new user account.
    
    Flow:
    1. Check if email/username already exists
    2. Create user with hashed password
    3. Generate JWT tokens
    4. Return tokens + user info
    """
    # Check for existing user
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    
    # Create the user
    new_user = create_user(
        db=db,
        email=user_data.email,
        username=user_data.username,
        password=user_data.password,
        full_name=user_data.full_name,
    )
    
    # Generate tokens
    token_data = {
        "user_id": new_user.id,
        "email": new_user.email,
        "username": new_user.username,
        "role": new_user.role.value,
    }
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(new_user),
    )


# ══════════════════════════════════════════════════════════════════════════════
# LOGIN
# ══════════════════════════════════════════════════════════════════════════════

@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate user and return JWT tokens.
    
    Flow:
    1. Find user by email
    2. Verify password
    3. Check account is active
    4. Generate new tokens
    5. Update last login time
    """
    # Find user
    user = get_user_by_email(db, credentials.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Contact an administrator.",
        )
    
    # Generate tokens
    token_data = {
        "user_id": user.id,
        "email": user.email,
        "username": user.username,
        "role": user.role.value,
    }
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    # Record login time
    update_last_login(db, user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


# ══════════════════════════════════════════════════════════════════════════════
# TOKEN VERIFICATION (Used by other services)
# ══════════════════════════════════════════════════════════════════════════════

@router.get("/verify", response_model=TokenVerifyResponse)
def verify_user_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Verify a JWT token and return user info.
    
    This endpoint is called by other microservices to validate tokens.
    It's like a bouncer checking your ID at the door.
    """
    token = credentials.credentials
    payload = verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type. Use an access token.",
        )
    
    return TokenVerifyResponse(
        user_id=payload["user_id"],
        email=payload["email"],
        username=payload["username"],
        role=payload["role"],
        is_active=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# TOKEN REFRESH
# ══════════════════════════════════════════════════════════════════════════════

@router.post("/refresh", response_model=TokenResponse)
def refresh_access_token(token_data: TokenRefresh, db: Session = Depends(get_db)):
    """
    Get a new access token using a refresh token.
    
    Why this exists:
    - Access tokens expire quickly (30 min) for security
    - Instead of logging in again, use refresh token to get new access token
    - Refresh tokens last longer (7 days)
    """
    payload = verify_token(token_data.refresh_token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token. Please log in again.",
        )
    
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type. Provide a refresh token.",
        )
    
    # Get fresh user data
    user = get_user_by_id(db, payload["user_id"])
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or deactivated.",
        )
    
    # Generate new tokens
    new_token_data = {
        "user_id": user.id,
        "email": user.email,
        "username": user.username,
        "role": user.role.value,
    }
    access_token = create_access_token(new_token_data)
    refresh_token = create_refresh_token(new_token_data)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


# ══════════════════════════════════════════════════════════════════════════════
# ROLE MANAGEMENT (Admin only)
# ══════════════════════════════════════════════════════════════════════════════

@router.put("/roles/update")
def update_role(
    role_update: UserRoleUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    """
    Update a user's IAM role (Admin only).
    
    This is the IAM equivalent of attaching a new policy to a user in AWS.
    Only admins can change roles.
    """
    # Verify the requesting user is an admin
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    if payload.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can modify user roles",
        )
    
    # Update the role
    updated_user = update_user_role(db, role_update.user_id, role_update.new_role)
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return {
        "message": f"Role updated to '{role_update.new_role.value}' for user {updated_user.username}",
        "user": UserResponse.model_validate(updated_user),
        "permissions": get_role_permissions(role_update.new_role.value),
    }


@router.get("/roles/permissions/{role_name}")
def get_permissions_for_role(role_name: str):
    """
    Get all permissions for a specific role.
    
    Useful for frontend to know what actions to show/hide.
    """
    permissions = get_role_permissions(role_name)
    if not permissions:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    
    return {
        "role": role_name,
        "permissions": permissions,
        "total_permissions": len(permissions),
    }


# ══════════════════════════════════════════════════════════════════════════════
# USER PROFILE
# ══════════════════════════════════════════════════════════════════════════════

@router.get("/me", response_model=UserResponse)
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    """Get the currently authenticated user's profile."""
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    user = get_user_by_id(db, payload["user_id"])
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return UserResponse.model_validate(user)


@router.get("/users", response_model=list[UserResponse])
def list_users(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
):
    """List all users (admin/librarian only)."""
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    if payload.get("role") not in ["admin", "librarian"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins and librarians can list users",
        )
    
    return get_all_users(db, skip=skip, limit=limit)
