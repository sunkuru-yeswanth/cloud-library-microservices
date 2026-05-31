"""
Storage Service - Main Entry Point
====================================
Handles file uploads/downloads to S3 and JSON data storage.

Run with:
    uvicorn app.main:app --port 8003 --reload
"""

from fastapi import FastAPI
from app.config import settings
from app.routes.files import router as files_router
from app.routes.json_storage import router as json_router


app = FastAPI(
    title=settings.SERVICE_NAME,
    description=(
        "## File & JSON Storage Microservice\n\n"
        "Handles:\n"
        "- File upload/download to AWS S3\n"
        "- JSON data storage and retrieval in S3\n"
        "- Pre-signed URL generation for temporary access\n"
        "- AWS Lambda integration for file processing\n"
    ),
    version="1.0.0",
)

app.include_router(files_router, prefix="/files", tags=["File Storage"])
app.include_router(json_router, prefix="/json", tags=["JSON Storage"])


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": settings.SERVICE_NAME}
