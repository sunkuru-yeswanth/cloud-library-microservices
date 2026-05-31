"""
Tests for Data Service
=======================
Tests book CRUD and JSON document operations.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db


# ── Test Database Setup ─────────────────────────────────────────────────────
SQLALCHEMY_TEST_URL = "sqlite:///./test_data.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)
client = TestClient(app)


# ── Book Tests ──────────────────────────────────────────────────────────────

TEST_BOOK = {
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "isbn": "9780132350884",
    "description": "A handbook of agile software craftsmanship",
    "category": "Software Engineering",
    "published_year": 2008,
    "pages": 464,
    "rating": 4.5,
    "available_copies": 3,
}


class TestBooks:
    def test_create_book(self):
        response = client.post("/books/", json=TEST_BOOK)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == TEST_BOOK["title"]
        assert data["author"] == TEST_BOOK["author"]
        assert data["id"] is not None

    def test_get_books(self):
        response = client.get("/books/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_book_by_id(self):
        # Create a book first
        create_response = client.post("/books/", json={
            **TEST_BOOK, "isbn": "1111111111111"
        })
        book_id = create_response.json()["id"]

        # Get it
        response = client.get(f"/books/{book_id}")
        assert response.status_code == 200
        assert response.json()["title"] == TEST_BOOK["title"]

    def test_get_nonexistent_book(self):
        response = client.get("/books/99999")
        assert response.status_code == 404

    def test_update_book(self):
        # Create
        create_response = client.post("/books/", json={
            **TEST_BOOK, "isbn": "2222222222222"
        })
        book_id = create_response.json()["id"]

        # Update
        response = client.put(f"/books/{book_id}", json={"title": "Updated Title"})
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"

    def test_delete_book(self):
        # Create
        create_response = client.post("/books/", json={
            **TEST_BOOK, "isbn": "3333333333333"
        })
        book_id = create_response.json()["id"]

        # Delete
        response = client.delete(f"/books/{book_id}")
        assert response.status_code == 204

        # Verify deleted
        response = client.get(f"/books/{book_id}")
        assert response.status_code == 404

    def test_search_books(self):
        client.post("/books/", json={**TEST_BOOK, "isbn": "4444444444444"})
        response = client.get("/books/?search=Clean")
        assert response.status_code == 200
        assert len(response.json()) > 0

    def test_filter_by_category(self):
        response = client.get("/books/?category=Software Engineering")
        assert response.status_code == 200


# ── JSON Document Tests ─────────────────────────────────────────────────────

TEST_DOCUMENT = {
    "document_key": "test-config-001",
    "data": {
        "theme": "dark",
        "language": "en",
        "features": ["auth", "storage"],
        "max_upload_size": 50,
    },
    "description": "Test configuration",
    "category": "config",
}


class TestJsonDocuments:
    def test_store_document(self):
        response = client.post("/documents/", json=TEST_DOCUMENT)
        assert response.status_code == 201
        data = response.json()
        assert data["document_key"] == TEST_DOCUMENT["document_key"]
        assert data["data"] == TEST_DOCUMENT["data"]
        assert data["version"] == 1

    def test_get_document_by_key(self):
        # Store first
        client.post("/documents/", json={
            **TEST_DOCUMENT, "document_key": "get-test-001"
        })

        response = client.get("/documents/key/get-test-001")
        assert response.status_code == 200
        assert response.json()["data"]["theme"] == "dark"

    def test_get_nonexistent_document(self):
        response = client.get("/documents/key/nonexistent")
        assert response.status_code == 404

    def test_update_document(self):
        # Store
        client.post("/documents/", json={
            **TEST_DOCUMENT, "document_key": "update-test-001"
        })

        # Update
        response = client.put("/documents/key/update-test-001", json={
            "data": {"theme": "light", "updated": True}
        })
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["theme"] == "light"
        assert data["version"] == 2  # Version incremented

    def test_delete_document(self):
        # Store
        client.post("/documents/", json={
            **TEST_DOCUMENT, "document_key": "delete-test-001"
        })

        # Delete
        response = client.delete("/documents/key/delete-test-001")
        assert response.status_code == 204

        # Verify deleted
        response = client.get("/documents/key/delete-test-001")
        assert response.status_code == 404

    def test_list_documents(self):
        response = client.get("/documents/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_duplicate_key_rejected(self):
        key = "duplicate-test-001"
        client.post("/documents/", json={**TEST_DOCUMENT, "document_key": key})
        response = client.post("/documents/", json={**TEST_DOCUMENT, "document_key": key})
        assert response.status_code == 409


class TestHealth:
    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
