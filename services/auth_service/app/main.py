"""
Auth Service - Main Entry Point
================================
Handles user registration, login, and token management.

Run with:
    uvicorn app.main:app --port 8001 --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.database import engine, Base
from app.routes.auth import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.SERVICE_NAME,
    description=(
        "## Authentication & Authorization Microservice\n\n"
        "Handles:\n"
        "- User Registration & Login\n"
        "- JWT Token Generation & Validation\n"
        "- Role-Based Access Control (IAM Roles)\n"
        "- Token Refresh\n"
    ),
    version="1.0.0",
    docs_url="/docs",
    lifespan=lifespan,
)

# Register routes
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint for service discovery."""
    return {"status": "healthy", "service": settings.SERVICE_NAME}
