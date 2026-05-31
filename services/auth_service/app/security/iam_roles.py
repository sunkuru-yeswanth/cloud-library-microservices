"""
IAM (Identity & Access Management) Roles
==========================================
Defines role-based permissions and access control.

BEGINNER EXPLANATION:
- IAM = Who can do what in the system
- Each user has a ROLE (admin, librarian, member, viewer)
- Each role has PERMISSIONS (what actions they can perform)
- Before any action, we check: "Does this user's role allow this?"

REAL-WORLD ANALOGY:
    Think of a hotel:
    - Guest (viewer): Can look around, read menus
    - Staff (member): Can use staff areas, borrow equipment
    - Manager (librarian): Can manage rooms, staff schedules
    - Owner (admin): Can do everything, hire/fire, change rules

AWS IAM COMPARISON:
    In AWS, IAM works similarly:
    - Users are assigned to Groups
    - Groups have Policies attached
    - Policies define allowed/denied Actions on Resources
    
    Our simplified version:
    - Users have Roles
    - Roles have Permissions
    - Permissions define allowed Actions
"""

from enum import Enum
from typing import List
from functools import wraps

from fastapi import HTTPException, status, Request


class Permission(str, Enum):
    """All possible permissions in the system."""
    
    # User management
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_MANAGE_ROLES = "user:manage_roles"
    
    # Book management
    BOOK_CREATE = "book:create"
    BOOK_READ = "book:read"
    BOOK_UPDATE = "book:update"
    BOOK_DELETE = "book:delete"
    
    # File/Storage operations
    FILE_UPLOAD = "file:upload"
    FILE_DOWNLOAD = "file:download"
    FILE_DELETE = "file:delete"
    FILE_LIST = "file:list"
    
    # JSON data operations
    JSON_STORE = "json:store"
    JSON_READ = "json:read"
    JSON_DELETE = "json:delete"
    
    # System operations
    SYSTEM_HEALTH = "system:health"
    SYSTEM_LOGS = "system:logs"


# ══════════════════════════════════════════════════════════════════════════════
# ROLE → PERMISSIONS MAPPING
# ══════════════════════════════════════════════════════════════════════════════

ROLE_PERMISSIONS: dict[str, List[Permission]] = {
    "admin": [
        # Admins can do EVERYTHING
        Permission.USER_CREATE,
        Permission.USER_READ,
        Permission.USER_UPDATE,
        Permission.USER_DELETE,
        Permission.USER_MANAGE_ROLES,
        Permission.BOOK_CREATE,
        Permission.BOOK_READ,
        Permission.BOOK_UPDATE,
        Permission.BOOK_DELETE,
        Permission.FILE_UPLOAD,
        Permission.FILE_DOWNLOAD,
        Permission.FILE_DELETE,
        Permission.FILE_LIST,
        Permission.JSON_STORE,
        Permission.JSON_READ,
        Permission.JSON_DELETE,
        Permission.SYSTEM_HEALTH,
        Permission.SYSTEM_LOGS,
    ],
    "librarian": [
        # Librarians can manage books and files, read users
        Permission.USER_READ,
        Permission.BOOK_CREATE,
        Permission.BOOK_READ,
        Permission.BOOK_UPDATE,
        Permission.BOOK_DELETE,
        Permission.FILE_UPLOAD,
        Permission.FILE_DOWNLOAD,
        Permission.FILE_LIST,
        Permission.JSON_STORE,
        Permission.JSON_READ,
        Permission.SYSTEM_HEALTH,
    ],
    "member": [
        # Members can read books, upload/download files
        Permission.USER_READ,
        Permission.BOOK_READ,
        Permission.FILE_UPLOAD,
        Permission.FILE_DOWNLOAD,
        Permission.FILE_LIST,
        Permission.JSON_STORE,
        Permission.JSON_READ,
        Permission.SYSTEM_HEALTH,
    ],
    "viewer": [
        # Viewers can only read (no modifications)
        Permission.BOOK_READ,
        Permission.FILE_DOWNLOAD,
        Permission.FILE_LIST,
        Permission.JSON_READ,
        Permission.SYSTEM_HEALTH,
    ],
}


def check_permission(role: str, required_permission: Permission) -> bool:
    """
    Check if a role has a specific permission.
    
    Args:
        role: The user's role (e.g., "admin", "member")
        required_permission: The permission needed for the action
    
    Returns:
        True if the role has the permission, False otherwise
    """
    role_perms = ROLE_PERMISSIONS.get(role, [])
    return required_permission in role_perms


def get_role_permissions(role: str) -> List[str]:
    """Get all permissions for a given role."""
    return [p.value for p in ROLE_PERMISSIONS.get(role, [])]


def require_permission(permission: Permission):
    """
    Dependency that checks if the current user has a required permission.
    
    Usage in routes:
        @router.post("/books", dependencies=[Depends(require_permission(Permission.BOOK_CREATE))])
        def create_book(...):
            ...
    """
    def permission_checker(request: Request):
        user_role = getattr(request.state, "role", None)
        if not user_role:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )
        
        if not check_permission(user_role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied. Required: {permission.value}. Your role: {user_role}",
            )
        return True
    
    return permission_checker
