"""Quick integration test script"""
import httpx
import json

BASE = "http://localhost:8000/api"

print("=" * 60)
print("  CLOUD LIBRARY - FULL INTEGRATION TEST")
print("=" * 60)

# 1. Login (user was already registered)
print("\n[1] LOGIN...")
r = httpx.post(f"{BASE}/auth/login", json={
    "email": "admin@library.com",
    "password": "password123"
})
print(f"    Status: {r.status_code}")
assert r.status_code == 200, f"Login failed: {r.text}"
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print(f"    Token received: {token[:40]}...")

# 2. Create books
print("\n[2] CREATE BOOKS...")
books_data = [
    {"title": "Clean Code", "author": "Robert Martin", "isbn": "9780132350884", "published_year": 2008, "category": "Programming"},
    {"title": "Design Patterns", "author": "Gang of Four", "isbn": "9780201633610", "published_year": 1994, "category": "Software"},
    {"title": "The Pragmatic Programmer", "author": "David Thomas", "isbn": "9780135957059", "published_year": 2019, "category": "Programming"},
]
for book in books_data:
    r = httpx.post(f"{BASE}/data/books", json=book, headers=headers)
    print(f"    Created: {book['title']} -> {r.status_code}")

# 3. List books
print("\n[3] LIST BOOKS...")
r = httpx.get(f"{BASE}/data/books", headers=headers)
print(f"    Status: {r.status_code}")
data = r.json()
if isinstance(data, list):
    print(f"    Found {len(data)} books")
    for b in data:
        print(f"      - {b.get('title', 'unknown')}")
else:
    print(f"    Response: {json.dumps(data, indent=2)[:200]}")

# 4. Store JSON document in DB
print("\n[4] STORE JSON DOCUMENT (PostgreSQL/SQLite)...")
r = httpx.post(f"{BASE}/data/documents", json={
    "document_key": "library-config",
    "data": {"theme": "dark", "language": "en", "max_borrow": 5},
    "description": "Library configuration",
    "category": "config"
}, headers=headers)
print(f"    Status: {r.status_code} {r.text[:100]}")

# 5. List documents
print("\n[5] LIST DOCUMENTS...")
r = httpx.get(f"{BASE}/data/documents", headers=headers)
print(f"    Status: {r.status_code} {r.text[:150]}")

# 6. Store JSON in S3 (local filesystem)
print("\n[6] STORE JSON IN S3 (local filesystem)...")
r = httpx.post(f"{BASE}/storage/json/store", json={
    "key": "reports/monthly-may-2026",
    "data": {"total_books": 3, "total_users": 1, "borrows": 0}
}, headers=headers)
print(f"    Status: {r.status_code} {r.text[:100]}")

# 7. List S3 JSON
print("\n[7] LIST S3 JSON FILES...")
r = httpx.get(f"{BASE}/storage/json", headers=headers)
print(f"    Status: {r.status_code} {r.text[:150]}")

# 8. Retrieve S3 JSON
print("\n[8] RETRIEVE S3 JSON...")
r = httpx.get(f"{BASE}/storage/json/reports/monthly-may-2026", headers=headers)
print(f"    Status: {r.status_code} {r.text[:150]}")

# 9. Upload file to S3 (local)
print("\n[9] UPLOAD FILE...")
import io
files = {"file": ("test-report.txt", b"Hello from Cloud Library! This is a test file.", "text/plain")}
r = httpx.post(f"{BASE}/storage/files/upload", files=files, headers=headers)
print(f"    Status: {r.status_code} {r.text[:150]}")

# 10. List files
print("\n[10] LIST FILES...")
r = httpx.get(f"{BASE}/storage/files", headers=headers)
print(f"    Status: {r.status_code} {r.text[:200]}")

print("\n" + "=" * 60)
print("  ALL TESTS COMPLETE!")
print("=" * 60)
