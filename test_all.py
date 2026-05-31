"""
Comprehensive Integration Test for Cloud Library Microservices
Tests: Auth, Books CRUD, Documents CRUD, File Storage, JSON Storage
"""
import httpx
import json
import time

BASE = 'http://localhost:8000/api'
results = []

def test(name, passed, detail=''):
    status = 'PASS' if passed else 'FAIL'
    results.append((status, name, detail))
    print(f'  [{status}] {name} {detail}')

print('=' * 60)
print('  COMPREHENSIVE FUNCTIONALITY TEST')
print('=' * 60)

# ============ 1. AUTH SERVICE ============
print('\n--- AUTH SERVICE (port 8001 via gateway 8000) ---')

# Test login
r = httpx.post(f'{BASE}/auth/login', json={'email': 'admin@library.com', 'password': 'password123'})
test('Login with valid credentials', r.status_code == 200, f'status={r.status_code}')
token = r.json().get('access_token', '')
test('JWT token returned', len(token) > 20, f'token_len={len(token)}')
h = {'Authorization': f'Bearer {token}'}

# Test login with wrong password
r = httpx.post(f'{BASE}/auth/login', json={'email': 'admin@library.com', 'password': 'wrong'})
test('Login with wrong password rejected', r.status_code in [401, 400], f'status={r.status_code}')

# Test register new user
ts = str(int(time.time()))
r = httpx.post(f'{BASE}/auth/register', json={'email': f'test{ts}@test.com', 'password': 'testpass123', 'full_name': 'Test User', 'username': f'testuser{ts}'})
test('Register new user', r.status_code in [200, 201], f'status={r.status_code}')

# Test auth with token
r = httpx.get(f'{BASE}/auth/me', headers=h)
test('Get current user (auth check)', r.status_code == 200, f'status={r.status_code}')

# ============ 2. BOOKS (DATA SERVICE) ============
print('\n--- BOOKS CRUD (port 8002 via gateway 8000) ---')

# List books
r = httpx.get(f'{BASE}/data/books/', headers=h)
test('List all books', r.status_code == 200, f'count={len(r.json())}')
book_count = len(r.json())

# Create book
new_book = {'title': 'Test Book ' + ts, 'author': 'Test Author', 'isbn': '978' + ts[:10], 'published_year': 2025, 'category': 'Testing'}
r = httpx.post(f'{BASE}/data/books/', json=new_book, headers=h)
test('Create new book', r.status_code in [200, 201], f'status={r.status_code}')
book_id = r.json().get('id') if r.status_code in [200, 201] else None

# Get single book
if book_id:
    r = httpx.get(f'{BASE}/data/books/{book_id}', headers=h)
    title = r.json().get('title', '?')
    test('Get book by ID', r.status_code == 200, f'title={title}')

# Update book
if book_id:
    r = httpx.put(f'{BASE}/data/books/{book_id}', json={'title': 'Updated Test Book', 'author': 'Updated Author'}, headers=h)
    test('Update book', r.status_code == 200, f'status={r.status_code}')

# Delete book
if book_id:
    r = httpx.delete(f'{BASE}/data/books/{book_id}', headers=h)
    test('Delete book', r.status_code in [200, 204], f'status={r.status_code}')

# Verify deletion
r = httpx.get(f'{BASE}/data/books/', headers=h)
test('Book count restored after delete', len(r.json()) == book_count, f'count={len(r.json())}')

# ============ 3. DOCUMENTS (DATA SERVICE) ============
print('\n--- DOCUMENTS CRUD (port 8002 via gateway 8000) ---')

# List documents
r = httpx.get(f'{BASE}/data/documents/', headers=h)
test('List all documents', r.status_code == 200, f'count={len(r.json())}')

# Create document
doc_key = f'test-doc-{ts}'
r = httpx.post(f'{BASE}/data/documents/', json={
    'document_key': doc_key,
    'data': {'test': True, 'timestamp': ts},
    'description': 'Integration test doc',
    'category': 'test'
}, headers=h)
test('Create document', r.status_code in [200, 201], f'status={r.status_code}')
doc_id = r.json().get('id') if r.status_code in [200, 201] else None

# Get document by ID (includes data field)
if doc_id:
    r = httpx.get(f'{BASE}/data/documents/{doc_id}', headers=h)
    has_data = 'data' in r.json() and r.json()['data'].get('test') == True
    test('Get document by ID (with data)', r.status_code == 200 and has_data, f'has_data={has_data}')

# Delete document by key
if doc_key:
    r = httpx.delete(f'{BASE}/data/documents/key/{doc_key}', headers=h)
    test('Delete document by key', r.status_code in [200, 204], f'status={r.status_code}')

# ============ 4. FILE STORAGE (LOCAL - replaces AWS S3) ============
print('\n--- FILE STORAGE (port 8003) [LOCAL filesystem - replaces AWS S3] ---')

# List files
r = httpx.get(f'{BASE}/storage/files/list', headers=h)
test('List files in storage', r.status_code == 200, f'count={len(r.json())}')

# Upload file
file_content = f'Integration test at {ts}\nThis verifies file upload works.'
files = {'file': (f'test-{ts}.txt', file_content.encode(), 'text/plain')}
r = httpx.post(f'{BASE}/storage/files/upload', files=files, headers=h)
test('Upload file', r.status_code in [200, 201], f'status={r.status_code}')
uploaded_filename = r.json().get('key', '') if r.status_code in [200, 201] else ''

# Verify file appears in list
r = httpx.get(f'{BASE}/storage/files/list', headers=h)
file_keys = [f.get('key', '') if isinstance(f, dict) else str(f) for f in r.json()]
test('Uploaded file appears in list', any(ts in k for k in file_keys), f'total_files={len(r.json())}')

# Download file
if uploaded_filename:
    r = httpx.get(f'{BASE}/storage/files/download/{uploaded_filename}', headers=h)
    test('Download file', r.status_code == 200 and len(r.content) > 0, f'size={len(r.content)} bytes')
    test('Downloaded content matches', ts.encode() in r.content, 'content_verified')

# Delete file
if uploaded_filename:
    r = httpx.delete(f'{BASE}/storage/files/{uploaded_filename}', headers=h)
    test('Delete file from storage', r.status_code in [200, 204], f'status={r.status_code}')

# ============ 5. JSON STORAGE (LOCAL - replaces AWS S3) ============
print('\n--- JSON STORAGE (port 8003) [LOCAL filesystem - replaces AWS S3] ---')

# List JSON entries
r = httpx.get(f'{BASE}/storage/json/list', headers=h)
test('List JSON entries', r.status_code == 200, f'count={len(r.json())}')

# Store JSON
test_data = {'result': 'success', 'tests_run': True, 'timestamp': ts}
r = httpx.post(f'{BASE}/storage/json/store', json={'key': f'test/integration-{ts}', 'data': test_data}, headers=h)
test('Store JSON data', r.status_code in [200, 201], f'status={r.status_code}')

# Retrieve JSON
r = httpx.get(f'{BASE}/storage/json/retrieve/test/integration-{ts}', headers=h)
retrieved = r.json().get('data', {}) if r.status_code == 200 else {}
test('Retrieve JSON by key', r.status_code == 200 and retrieved.get('result') == 'success', f'data_matches={retrieved.get("result") == "success"}')

# Delete JSON
r = httpx.delete(f'{BASE}/storage/json/{f"test/integration-{ts}"}', headers=h)
test('Delete JSON entry', r.status_code in [200, 204], f'status={r.status_code}')

# Verify deletion
r = httpx.get(f'{BASE}/storage/json/retrieve/test/integration-{ts}', headers=h)
test('Verify JSON deleted (404)', r.status_code == 404, f'status={r.status_code}')

# ============ 6. GATEWAY HEALTH ============
print('\n--- API GATEWAY & SERVICE HEALTH ---')

r = httpx.get(f'{BASE}/services/health', timeout=5)
test('Gateway services health endpoint', r.status_code == 200, f'status={r.status_code}')

# Direct service checks
for name, port in [('Auth', 8001), ('Data', 8002), ('Storage', 8003)]:
    try:
        r = httpx.get(f'http://localhost:{port}/health', timeout=3)
        test(f'{name} service direct health', r.status_code == 200, f'port={port}')
    except Exception as e:
        test(f'{name} service direct health', False, str(e)[:50])

# ============ SUMMARY ============
print('\n' + '=' * 60)
passed = sum(1 for s, _, _ in results if s == 'PASS')
failed = sum(1 for s, _, _ in results if s == 'FAIL')
total = len(results)
print(f'  RESULTS: {passed} passed, {failed} failed, {total} total')
pct = (passed / total * 100) if total > 0 else 0
print(f'  SUCCESS RATE: {pct:.0f}%')
print('=' * 60)

if failed > 0:
    print('\n  FAILURES:')
    for s, n, d in results:
        if s == 'FAIL':
            print(f'    - {n} ({d})')
else:
    print('\n  ALL TESTS PASSED! Backend is fully operational.')

print('\n  NOTE: AWS S3 is NOT used. Storage runs on LOCAL filesystem.')
print('  Files stored in: ./local_storage/files/')
print('  JSON stored in:  ./local_storage/json/')
