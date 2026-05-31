"""
Auth Middleware - Shared authentication middleware for all services
==================================================================
This middleware validates JWT tokens from incoming requests and
attaches user information to the request state.
"""

import httpx
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware


security = HTTPBearer()


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Middleware that intercepts every request and validates the JWT token.
    
    How it works:
    1. Extracts the Bearer token from the Authorization header
    2. Sends the token to the Auth Service for validation
    3. If valid, attaches user info to request.state
    4. If invalid, returns 401 Unauthorized
    """

    def __init__(self, app, auth_service_url: str, exclude_paths: list = None):
        super().__init__(app)
        self.auth_service_url = auth_service_url
        # Paths that don't require authentication
        self.exclude_paths = exclude_paths or ["/docs", "/redoc", "/openapi.json", "/health"]

    async def dispatch(self, request: Request, call_next):
        # Skip authentication for excluded paths
        if any(request.url.path.startswith(path) for path in self.exclude_paths):
            return await call_next(request)

        # Extract token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid Authorization header",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = auth_header.split(" ")[1]

        try:
            # Validate token with Auth Service
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.auth_service_url}/auth/verify",
                    headers={"Authorization": f"Bearer {token}"},
                )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired token",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            # Attach user data to request state
            user_data = response.json()
            request.state.user = user_data
            request.state.user_id = user_data.get("user_id")
            request.state.role = user_data.get("role")

        except httpx.RequestError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Auth service unavailable",
            )

        return await call_next(request)
