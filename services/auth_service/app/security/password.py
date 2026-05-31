"""
Password Hashing Utilities
===========================
Securely hash and verify passwords using bcrypt directly.

BEGINNER EXPLANATION:
- NEVER store passwords as plain text (if database is hacked, all passwords leak)
- Instead, we "hash" the password (one-way transformation)
- When user logs in, we hash their input and compare with stored hash
- bcrypt adds "salt" (random data) so identical passwords have different hashes

Example:
    "MyPassword123" → "$2b$12$LJ3m4sMKf.F8bV7g9x..." (impossible to reverse)

┌─────────────────────────────────────────────────────────────────────────┐
│ NOTE: This file uses bcrypt directly (not passlib).                     │
│ Original code used: from passlib.context import CryptContext            │
│                     pwd_context = CryptContext(schemes=["bcrypt"])       │
│                                                                         │
│ We switched because passlib has a compatibility bug with bcrypt>=4.1    │
│ (passlib tries to access bcrypt.__about__ which was removed).           │
│                                                                         │
│ If passlib gets fixed in future, you can switch back to:                │
│   from passlib.context import CryptContext                              │
│   pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")     │
│   hash_password = pwd_context.hash                                      │
│   verify_password = pwd_context.verify                                  │
│                                                                         │
│ This does NOT affect PostgreSQL migration - works with both databases.  │
└─────────────────────────────────────────────────────────────────────────┘
"""

import bcrypt


def hash_password(password: str) -> str:
    """
    Hash a plain-text password.
    
    Args:
        password: The plain text password from the user
    
    Returns:
        Hashed password string (safe to store in database)
    """
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: What the user typed in the login form
        hashed_password: What's stored in the database
    
    Returns:
        True if passwords match, False otherwise
    """
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )
