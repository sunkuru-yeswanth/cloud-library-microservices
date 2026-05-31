"""
Data Service - Main Entry Point
================================
Manages books and JSON document storage in PostgreSQL.

Run with:
    uvicorn app.main:app --port 8002 --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.database import engine, Base
from app.routes.books import router as books_router
from app.routes.documents import router as documents_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.SERVICE_NAME,
    description=(
        "## Data Management Microservice\n\n"
        "Handles:\n"
        "- Book catalog CRUD operations\n"
        "- JSON document storage and retrieval in PostgreSQL\n"
        "- Full-text search\n"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(books_router, prefix="/books", tags=["Books"])
app.include_router(documents_router, prefix="/documents", tags=["JSON Documents"])


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": settings.SERVICE_NAME}
