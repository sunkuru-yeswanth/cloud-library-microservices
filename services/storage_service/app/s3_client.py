"""
Local Storage Client - Replaces AWS S3 for local development
==============================================================
This mimics the S3Client interface but stores files on the local filesystem.
No AWS account or Docker needed!

Files are stored in:
    ./local_storage/files/    (for file uploads)
    ./local_storage/json/     (for JSON documents)

┌─────────────────────────────────────────────────────────────────────────────┐
│ AWS S3 SWITCH: To use real AWS S3 instead of local filesystem:             │
│                                                                             │
│ 1. pip install boto3                                                        │
│                                                                             │
│ 2. Replace this ENTIRE file with the original S3 implementation:           │
│    - Use boto3.client('s3') instead of local file operations               │
│    - upload_file → s3.put_object(Bucket=bucket, Key=key, Body=content)     │
│    - download_file → s3.get_object(Bucket=bucket, Key=key)                 │
│    - delete_file → s3.delete_object(Bucket=bucket, Key=key)                │
│    - list_files → s3.list_objects_v2(Bucket=bucket, Prefix=prefix)         │
│                                                                             │
│ 3. Set real AWS credentials in services/storage_service/.env:              │
│    AWS_ACCESS_KEY_ID=AKIA...your_key                                        │
│    AWS_SECRET_ACCESS_KEY=your_secret                                        │
│    AWS_REGION=us-east-1                                                     │
│    S3_BUCKET_NAME=your-bucket-name                                          │
│    S3_JSON_BUCKET_NAME=your-json-bucket                                     │
│                                                                             │
│ 4. Create S3 buckets in AWS Console or CLI:                                 │
│    aws s3 mb s3://your-bucket-name                                          │
│    aws s3 mb s3://your-json-bucket                                          │
│                                                                             │
│ 5. (Optional) Set up IAM user with S3 permissions:                         │
│    - AmazonS3FullAccess policy (or more restrictive custom policy)          │
│                                                                             │
│ 6. Delete the local_storage/ folder (no longer needed)                     │
│                                                                             │
│ Example boto3 S3Client class structure:                                     │
│                                                                             │
│   import boto3                                                              │
│   class S3Client:                                                           │
│       def __init__(self):                                                   │
│           self.s3 = boto3.client('s3',                                      │
│               aws_access_key_id=settings.AWS_ACCESS_KEY_ID,                 │
│               aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,         │
│               region_name=settings.AWS_REGION)                              │
│           self.bucket = settings.S3_BUCKET_NAME                             │
│           self.json_bucket = settings.S3_JSON_BUCKET_NAME                   │
│                                                                             │
│       def upload_file(self, file_content, file_key, content_type, ...):     │
│           self.s3.put_object(                                               │
│               Bucket=self.bucket, Key=file_key,                             │
│               Body=file_content, ContentType=content_type)                  │
│                                                                             │
│       def download_file(self, file_key):                                    │
│           resp = self.s3.get_object(Bucket=self.bucket, Key=file_key)       │
│           return {"content": resp['Body'].read(), ...}                      │
│                                                                             │
│       def delete_file(self, file_key):                                      │
│           self.s3.delete_object(Bucket=self.bucket, Key=file_key)           │
│                                                                             │
│       def list_files(self, prefix=""):                                      │
│           resp = self.s3.list_objects_v2(Bucket=self.bucket, Prefix=prefix) │
│           return [{"key": obj['Key'], ...} for obj in resp.get('Contents',[])]│
└─────────────────────────────────────────────────────────────────────────────┘
"""

import json
import os
from datetime import datetime
from typing import Optional

from app.config import settings


# Base directory for local storage
STORAGE_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "local_storage")
FILES_DIR = os.path.join(STORAGE_BASE, "files")
JSON_DIR = os.path.join(STORAGE_BASE, "json")

# Create directories if they don't exist
os.makedirs(FILES_DIR, exist_ok=True)
os.makedirs(JSON_DIR, exist_ok=True)


class S3Client:
    """
    Local filesystem storage that mimics S3 interface.
    Drop-in replacement for development without AWS.
    """

    def __init__(self):
        """Initialize local storage directories."""
        self.file_bucket = FILES_DIR
        self.json_bucket = JSON_DIR

    # ══════════════════════════════════════════════════════════════════════════
    # FILE OPERATIONS
    # ══════════════════════════════════════════════════════════════════════════

    def upload_file(
        self,
        file_content: bytes,
        file_key: str,
        content_type: str = "application/octet-stream",
        metadata: dict = None,
    ) -> dict:
        """Upload a file to local storage."""
        file_path = os.path.join(self.file_bucket, file_key.replace("/", os.sep))
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, "wb") as f:
            f.write(file_content)

        # Store metadata alongside
        if metadata:
            meta_path = file_path + ".meta.json"
            with open(meta_path, "w") as f:
                json.dump(metadata, f)

        return {
            "key": file_key,
            "bucket": "local-storage",
            "size_bytes": len(file_content),
            "content_type": content_type,
            "url": f"/files/download/{file_key}",
            "uploaded_at": datetime.utcnow().isoformat(),
        }

    def download_file(self, file_key: str) -> dict:
        """Download a file from local storage."""
        file_path = os.path.join(self.file_bucket, file_key.replace("/", os.sep))

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File '{file_key}' not found")

        with open(file_path, "rb") as f:
            content = f.read()

        stat = os.stat(file_path)
        return {
            "content": content,
            "content_type": "application/octet-stream",
            "size_bytes": stat.st_size,
            "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "metadata": {},
        }

    def delete_file(self, file_key: str) -> bool:
        """Delete a file from local storage."""
        file_path = os.path.join(self.file_bucket, file_key.replace("/", os.sep))
        if os.path.exists(file_path):
            os.remove(file_path)
            meta_path = file_path + ".meta.json"
            if os.path.exists(meta_path):
                os.remove(meta_path)
        return True

    def list_files(self, prefix: str = "", max_keys: int = 100) -> list:
        """List files in local storage."""
        files = []
        search_dir = os.path.join(self.file_bucket, prefix.replace("/", os.sep)) if prefix else self.file_bucket

        if not os.path.exists(search_dir):
            search_dir = self.file_bucket

        for root, _, filenames in os.walk(search_dir):
            for filename in filenames:
                if filename.endswith(".meta.json"):
                    continue
                filepath = os.path.join(root, filename)
                rel_path = os.path.relpath(filepath, self.file_bucket).replace(os.sep, "/")
                stat = os.stat(filepath)
                files.append({
                    "key": rel_path,
                    "size_bytes": stat.st_size,
                    "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
                if len(files) >= max_keys:
                    return files

        return files

    def generate_presigned_url(self, file_key: str, expiration: int = 3600) -> str:
        """Generate a download URL (returns local path for dev)."""
        return f"/files/download/{file_key}"

    # ══════════════════════════════════════════════════════════════════════════
    # JSON STORAGE OPERATIONS
    # ══════════════════════════════════════════════════════════════════════════

    def store_json(self, key: str, data: dict, metadata: dict = None) -> dict:
        """Store JSON data to local filesystem."""
        safe_key = key.replace("/", os.sep)
        file_path = os.path.join(self.json_bucket, f"{safe_key}.json")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        json_bytes = json.dumps(data, indent=2, default=str).encode("utf-8")
        with open(file_path, "wb") as f:
            f.write(json_bytes)

        return {
            "key": key,
            "bucket": "local-json-storage",
            "size_bytes": len(json_bytes),
            "stored_at": datetime.utcnow().isoformat(),
        }

    def retrieve_json(self, key: str) -> dict:
        """Retrieve JSON data from local filesystem."""
        safe_key = key.replace("/", os.sep)
        file_path = os.path.join(self.json_bucket, f"{safe_key}.json")

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"JSON document '{key}' not found")

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        stat = os.stat(file_path)
        return {
            "key": key,
            "data": json.loads(content),
            "size_bytes": stat.st_size,
            "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        }

    def delete_json(self, key: str) -> bool:
        """Delete a JSON document from local storage."""
        safe_key = key.replace("/", os.sep)
        file_path = os.path.join(self.json_bucket, f"{safe_key}.json")
        if os.path.exists(file_path):
            os.remove(file_path)
        return True

    def list_json_documents(self, prefix: str = "", max_keys: int = 100) -> list:
        """List all JSON documents in local storage."""
        documents = []

        for root, _, filenames in os.walk(self.json_bucket):
            for filename in filenames:
                if not filename.endswith(".json"):
                    continue
                filepath = os.path.join(root, filename)
                rel_path = os.path.relpath(filepath, self.json_bucket).replace(os.sep, "/")
                key = rel_path.replace(".json", "")

                if prefix and not key.startswith(prefix):
                    continue

                stat = os.stat(filepath)
                documents.append({
                    "key": key,
                    "size_bytes": stat.st_size,
                    "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
                if len(documents) >= max_keys:
                    return documents

        return documents


# Singleton instance
s3_client = S3Client()
