"""
JWT Token Handler
==================
Creates and validates JSON Web Tokens (JWT).

BEGINNER EXPLANATION:
- JWT is like a digital ID card that proves who you are
- When you log in, the server gives you a token (your ID card)
- For every future request, you show this token instead of your password
- The token has an expiration date (like a parking ticket)

TOKEN STRUCTURE:
    header.payload.signature
    
    Header:  {"alg": "HS256", "typ": "JWT"}
    Payload: {"user_id": 1, "email": "...", "role": "admin", "exp": 1234567890}
    Signature: HMAC-SHA256(header + payload, secret_key)
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt

from app.config import settings


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a new JWT access token.
    
    Args:
        data: Dictionary with user info to encode in the token
        expires_delta: Custom expiration time (optional)
    
    Returns:
        Encoded JWT string
    
    Example:
        token = create_access_token({"user_id": 1, "email": "john@example.com"})
    """
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),  # Issued at
        "type": "access",
    })
    
    # Encode and sign the token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    Create a refresh token (longer-lived, used to get new access tokens).
    
    Refresh tokens last longer (days) while access tokens are short-lived (minutes).
    This is a security best practice:
    - If an access token is stolen, it expires quickly
    - The refresh token is only sent occasionally to get new access tokens
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh",
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: The JWT string to verify
    
    Returns:
        Decoded payload dict if valid, None if invalid/expired
    
    Security checks performed:
    1. Signature verification (not tampered with)
    2. Expiration check (not expired)
    3. Algorithm verification (correct algorithm used)
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return payload
    except JWTError:
        return None
