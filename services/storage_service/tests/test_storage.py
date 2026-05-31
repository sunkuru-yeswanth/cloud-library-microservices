"""
Tests for Storage Service
==========================
Tests file upload/download and JSON storage with mocked S3.

Uses 'moto' library to mock AWS S3 (no real AWS needed for tests).
"""

import json
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class TestHealth:
    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestFileUpload:
    @patch("app.routes.files.s3_client")
    def test_upload_file_success(self, mock_s3):
        """Test file upload with mocked S3."""
        mock_s3.upload_file.return_value = {
            "key": "uploads/20240101_test.txt",
            "bucket": "test-bucket",
            "size_bytes": 13,
            "content_type": "text/plain",
            "url": "https://test-bucket.s3.amazonaws.com/uploads/20240101_test.txt",
            "uploaded_at": "2024-01-01T00:00:00",
        }

        response = client.post(
            "/files/upload",
            files={"file": ("test.txt", b"Hello, World!", "text/plain")},
        )
        assert response.status_code == 201
        assert "key" in response.json()

    @patch("app.routes.files.s3_client")
    def test_list_files(self, mock_s3):
        """Test listing files from S3."""
        mock_s3.list_files.return_value = [
            {"key": "uploads/file1.txt", "size_bytes": 100, "last_modified": "2024-01-01"},
            {"key": "uploads/file2.pdf", "size_bytes": 5000, "last_modified": "2024-01-02"},
        ]

        response = client.get("/files/list")
        assert response.status_code == 200
        assert len(response.json()) == 2


class TestJsonStorage:
    @patch("app.routes.json_storage.s3_client")
    def test_store_json(self, mock_s3):
        """Test storing JSON data in S3."""
        mock_s3.store_json.return_value = {
            "key": "test-data",
            "bucket": "json-bucket",
            "size_bytes": 50,
            "stored_at": "2024-01-01T00:00:00",
        }

        response = client.post("/json/store", json={
            "key": "test-data",
            "data": {"message": "hello", "count": 42},
        })
        assert response.status_code == 201
        assert response.json()["key"] == "test-data"

    @patch("app.routes.json_storage.s3_client")
    def test_retrieve_json(self, mock_s3):
        """Test retrieving JSON data from S3."""
        mock_s3.retrieve_json.return_value = {
            "key": "test-data",
            "data": {"message": "hello", "count": 42},
            "size_bytes": 50,
            "last_modified": "2024-01-01T00:00:00",
        }

        response = client.get("/json/retrieve/test-data")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["message"] == "hello"
        assert data["data"]["count"] == 42

    @patch("app.routes.json_storage.s3_client")
    def test_retrieve_nonexistent_json(self, mock_s3):
        """Test retrieving non-existent JSON returns 404."""
        mock_s3.retrieve_json.side_effect = FileNotFoundError("Not found")

        response = client.get("/json/retrieve/nonexistent")
        assert response.status_code == 404

    @patch("app.routes.json_storage.s3_client")
    def test_list_json_documents(self, mock_s3):
        """Test listing JSON documents."""
        mock_s3.list_json_documents.return_value = [
            {"key": "doc1", "size_bytes": 100, "last_modified": "2024-01-01"},
            {"key": "doc2", "size_bytes": 200, "last_modified": "2024-01-02"},
        ]

        response = client.get("/json/list")
        assert response.status_code == 200
        assert len(response.json()) == 2
