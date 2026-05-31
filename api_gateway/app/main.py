"""
API Gateway - Main Entry Point
================================
Single entry point that routes requests to the correct microservice.

BEGINNER EXPLANATION:
    Think of the API Gateway like a reception desk at a large company:
    
    Without Gateway (Bad):
        Client → Auth Service (port 8001)
        Client → Data Service (port 8002)
        Client → Storage Service (port 8003)
        
        Problem: Client needs to know all service URLs!
    
    With Gateway (Good):
        Client → API Gateway (port 8000) → Routes to correct service
        
        Benefits:
        - Single URL for clients
        - Centralized authentication
        - Rate limiting
        - Request logging
        - Load balancing

Run with:
    uvicorn app.main:app --port 8000 --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.proxy import router as proxy_router


app = FastAPI(
    title=settings.SERVICE_NAME,
    description=(
        "## API Gateway - Single Entry Point\n\n"
        "Routes requests to the correct microservice:\n"
        "- `/api/auth/*` → Auth Service (registration, login, tokens)\n"
        "- `/api/data/*` → Data Service (books, JSON documents)\n"
        "- `/api/storage/*` → Storage Service (S3 files, JSON in S3)\n\n"
        "All requests (except login/register) require a Bearer token.\n"
    ),
    version="1.0.0",
)

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(proxy_router, prefix="/api")


@app.get("/health", tags=["Health"])
def health_check():
    """Gateway health check."""
    return {"status": "healthy", "service": settings.SERVICE_NAME}


@app.get("/", tags=["Info"])
def root():
    """API information and available endpoints."""
    return {
        "service": "Cloud Library Microservices",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "auth": "/api/auth/",
            "books": "/api/data/books/",
            "documents": "/api/data/documents/",
            "files": "/api/storage/files/",
            "json_storage": "/api/storage/json/",
        },
    }
