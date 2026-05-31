# CRUD Operations - Complete Request Flow Guide

## Step-by-Step Execution Trace for Every Operation

---

## Table of Contents

1. [How to Read This Guide](#how-to-read-this-guide)
2. [User Registration (CREATE User)](#1-user-registration-create-user)
3. [User Login (Authentication)](#2-user-login-authentication)
4. [Create a Book (CREATE with Auth)](#3-create-a-book-create-with-authentication)
5. [Get All Books (READ)](#4-get-all-books-read)
6. [Get Single Book (READ by ID)](#5-get-single-book-read-by-id)
7. [Update a Book (UPDATE with Auth)](#6-update-a-book-update-with-authentication)
8. [Delete a Book (DELETE with Auth)](#7-delete-a-book-delete-with-authentication)
9. [Store JSON Document (CREATE)](#8-store-json-document-create)
10. [Retrieve JSON Document (READ)](#9-retrieve-json-document-read)
11. [Upload File to S3 (CREATE)](#10-upload-file-to-s3-create)
12. [Download File from S3 (READ)](#11-download-file-from-s3-read)
13. [Store JSON in S3 (CREATE)](#12-store-json-in-s3-create)
14. [Update User Role (UPDATE - Admin Only)](#13-update-user-role-update---admin-only)
15. [Token Refresh Flow](#14-token-refresh-flow)
16. [Complete File-to-File Map](#15-complete-file-to-file-map)

---

## How to Read This Guide

Each operation is traced **line by line** showing:
- 📍 **Where** the request currently is (which file)
- ➡️ **What happens** at each step
- 📄 **Which file** handles it next
- 💾 **What the database/S3 does**

### File Location Reference

```
api_gateway/app/main.py          → Entry point (port 8000)
api_gateway/app/proxy.py         → Forwards requests to services

services/auth_service/app/
├── main.py                      → Auth app entry
├── routes/auth.py               → Auth endpoints
├── crud/user.py                 → Database operations for users
├── models/user.py               → User table definition
├── schemas/user.py              → Request/Response validation
├── security/jwt_handler.py      → Token creation/verification
├── security/password.py         → Password hashing
└── security/iam_roles.py        → Permission checks

services/data_service/app/
├── main.py                      → Data app entry
├── routes/books.py              → Book endpoints
├── routes/documents.py          → JSON document endpoints
├── crud/book.py                 → Database operations for books
├── crud/document.py             → Database operations for documents
├── models/book.py               → Book table definition
├── models/document.py           → JSON document table definition
└── schemas/                     → Request/Response validation

services/storage_service/app/
├── main.py                      → Storage app entry
├── routes/files.py              → File upload/download endpoints
├── routes/json_storage.py       → S3 JSON storage endpoints
└── s3_client.py                 → AWS S3 operations
```

---

## 1. User Registration (CREATE User)

### What the User Sends

```http
POST http://localhost:8000/api/auth/register
Content-Type: application/json

{
    "email": "john@example.com",
    "username": "john_doe",
    "password": "SecurePass123!",
    "full_name": "John Doe"
}
```

### Step-by-Step Execution

```
STEP 1: Request arrives at API Gateway
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: api_gateway/app/main.py (Line 46)
   FastAPI receives: POST /api/auth/register
   URL starts with "/api" → routes to proxy router

📍 File: api_gateway/app/proxy.py (Line 85)
   Function: auth_proxy(path="register", request=...)
   Builds target URL: "http://localhost:8001/auth/register"
   Calls: proxy_request(request, target_url)

📍 File: api_gateway/app/proxy.py (Line 42-70)
   Function: proxy_request()
   - Copies headers from original request
   - Removes "host" header (wrong for backend)
   - Reads request body (the JSON we sent)
   - Creates httpx.AsyncClient
   - Sends POST to http://localhost:8001/auth/register
   - Passes body and headers along
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Request arrives at Auth Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/main.py (Line 37)
   FastAPI receives: POST /auth/register
   Matches router with prefix="/auth" → goes to auth_router

📍 File: services/auth_service/app/routes/auth.py (Line 56)
   Function: register(user_data: UserRegister, db: Session)
   
   DEPENDENCY INJECTION happens first:
   - FastAPI sees "db: Session = Depends(get_db)"
   - Calls get_db() from database.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Database Session Created
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/database.py (Line 40-46)
   Function: get_db()
   - Creates new database session: db = SessionLocal()
   - Yields it to the route function
   - (Will close it after the route finishes)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Request Body Validation (Pydantic)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/schemas/user.py (Line 26-30)
   Class: UserRegister
   Pydantic validates the incoming JSON:
   ✓ email: "john@example.com" → Valid EmailStr
   ✓ username: "john_doe" → Length 3-50, valid
   ✓ password: "SecurePass123!" → Length 8-100, valid
   ✓ full_name: "John Doe" → Optional, valid
   
   If ANY validation fails → 422 Unprocessable Entity (automatic)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Check for Duplicate Email
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 67)
   Calls: get_user_by_email(db, user_data.email)

📍 File: services/auth_service/app/crud/user.py (Line 52)
   Function: get_user_by_email(db, "john@example.com")
   Executes SQL: SELECT * FROM users WHERE email = 'john@example.com'
   
💾 PostgreSQL: Searches users table → Returns None (no match)

📍 Back to: services/auth_service/app/routes/auth.py (Line 68)
   Result is None → Email not taken → Continue
   (If email existed → raise HTTPException 409 Conflict)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 6: Create User in Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 73)
   Calls: create_user(db, email, username, password, full_name)

📍 File: services/auth_service/app/crud/user.py (Line 23-47)
   Function: create_user(...)
   
   Step 6a: Hash the password
   📍 File: services/auth_service/app/security/password.py (Line 32)
      Function: hash_password("SecurePass123!")
      bcrypt generates salt + hash:
      "SecurePass123!" → "$2b$12$LJ3m4sMKf.F8bV7g9x..."
      (This is irreversible - you cannot get the password back)
   
   Step 6b: Create User object
   📍 File: services/auth_service/app/models/user.py (Line 41-65)
      Creates User instance:
      - id: (auto-generated by PostgreSQL)
      - email: "john@example.com"
      - username: "john_doe"
      - hashed_password: "$2b$12$LJ3m4sMKf..."
      - full_name: "John Doe"
      - role: UserRole.MEMBER (default)
      - is_active: True (default)
      - created_at: 2024-01-01T00:00:00 (auto)
   
   Step 6c: Save to database
      db.add(db_user)     → Stage the insert
      db.commit()         → Execute: INSERT INTO users VALUES(...)
      db.refresh(db_user) → Reload to get auto-generated ID
   
💾 PostgreSQL: INSERT INTO users (email, username, hashed_password, ...)
              VALUES ('john@example.com', 'john_doe', '$2b$12$...', ...)
              RETURNING id;
              → id = 1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 7: Generate JWT Tokens
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 80-82)
   Prepares token data:
   token_data = {
       "user_id": 1,
       "email": "john@example.com",
       "username": "john_doe",
       "role": "member"
   }

   Step 7a: Create Access Token
   📍 File: services/auth_service/app/security/jwt_handler.py (Line 33-55)
      Function: create_access_token(token_data)
      - Copies token_data
      - Adds "exp": now + 30 minutes
      - Adds "iat": now (issued at)
      - Adds "type": "access"
      - Signs with JWT_SECRET_KEY using HS256 algorithm
      - Returns: "eyJhbGciOiJIUzI1NiIsInR5cCI6..."
   
   Step 7b: Create Refresh Token
   📍 File: services/auth_service/app/security/jwt_handler.py (Line 58-79)
      Function: create_refresh_token(token_data)
      - Same as above but:
      - "exp": now + 7 days (lives longer)
      - "type": "refresh"
      - Returns: "eyJhbGciOiJIUzI1NiIsInR5cCI6..."
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 8: Build Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 85-91)
   Creates TokenResponse:
   
📍 File: services/auth_service/app/schemas/user.py (Line 57-64)
   Pydantic serializes the response:
   - access_token: "eyJhbGci..."
   - refresh_token: "eyJhbGci..."
   - token_type: "bearer"
   - expires_in: 1800 (30 min × 60 sec)
   - user: UserResponse (id, email, username, role, etc.)
   
   NOTE: Password is NEVER included in UserResponse!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 9: Response Travels Back
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/database.py (Line 44-46)
   get_db() finally block: db.close() → Closes database session

📍 File: api_gateway/app/proxy.py (Line 62-67)
   proxy_request() receives the response from Auth Service
   - Reads response.json()
   - Returns JSONResponse with status 201

📍 File: Client receives:
   HTTP 201 Created
   {
       "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
       "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
       "token_type": "bearer",
       "expires_in": 1800,
       "user": {
           "id": 1,
           "email": "john@example.com",
           "username": "john_doe",
           "full_name": "John Doe",
           "role": "member",
           "is_active": true,
           "is_verified": false,
           "created_at": "2024-01-01T00:00:00"
       }
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMPLETE PATH SUMMARY:
Client → api_gateway/main.py → api_gateway/proxy.py → 
auth_service/main.py → auth_service/routes/auth.py →
  → database.py (get session)
  → schemas/user.py (validate input)
  → crud/user.py → security/password.py (hash password)
  → crud/user.py → models/user.py (create model)
  → crud/user.py → PostgreSQL (INSERT)
  → security/jwt_handler.py (create tokens)
  → schemas/user.py (validate output)
← api_gateway/proxy.py ← Client
```

---

## 2. User Login (Authentication)

### What the User Sends

```http
POST http://localhost:8000/api/auth/login
Content-Type: application/json

{
    "email": "john@example.com",
    "password": "SecurePass123!"
}
```

### Step-by-Step Execution

```
STEP 1: API Gateway Routes Request
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: api_gateway/app/proxy.py (Line 85)
   POST /api/auth/login → target: http://localhost:8001/auth/login
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Auth Service Receives Request
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 99)
   Function: login(credentials: UserLogin, db: Session)
   
📍 File: services/auth_service/app/schemas/user.py (Line 33-35)
   Pydantic validates UserLogin:
   ✓ email: "john@example.com" → Valid
   ✓ password: "SecurePass123!" → Valid
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Find User by Email
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 110)
   Calls: get_user_by_email(db, "john@example.com")

📍 File: services/auth_service/app/crud/user.py (Line 52-53)
   SQL: SELECT * FROM users WHERE email = 'john@example.com'

💾 PostgreSQL: Returns user row (id=1, email=..., hashed_password=..., role=member)

📍 Back to routes/auth.py (Line 111-115)
   user is not None → Continue
   (If None → 401 "Invalid email or password")
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Verify Password
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 118)
   Calls: verify_password("SecurePass123!", user.hashed_password)

📍 File: services/auth_service/app/security/password.py (Line 44-45)
   Function: verify_password(plain_password, hashed_password)
   - bcrypt hashes "SecurePass123!" with the same salt
   - Compares result with stored hash
   - Returns True (passwords match!)
   
   (If False → 401 "Invalid email or password")
   
   WHY "Invalid email or password" (not "wrong password")?
   → Security: Don't tell attackers which field was wrong!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Check Account Active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 124-128)
   Checks: user.is_active == True
   ✓ Account is active → Continue
   (If deactivated → 403 "Account is deactivated")
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 6: Generate Tokens (Same as Registration Step 7)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/security/jwt_handler.py
   Creates access_token (30 min) and refresh_token (7 days)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 7: Update Last Login Time
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 140)
   Calls: update_last_login(db, user.id)

📍 File: services/auth_service/app/crud/user.py (Line 75-79)
   SQL: UPDATE users SET last_login = NOW() WHERE id = 1

💾 PostgreSQL: Updates last_login column
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 8: Return Response (same as Registration Step 8-9)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Response: HTTP 200 OK with tokens + user data

COMPLETE PATH:
Client → Gateway/proxy.py → auth/routes/auth.py →
  → crud/user.py (find user) → PostgreSQL
  → security/password.py (verify password)
  → security/jwt_handler.py (create tokens)
  → crud/user.py (update last_login) → PostgreSQL
← Gateway/proxy.py ← Client
```

---

## 3. Create a Book (CREATE with Authentication)

### What the User Sends

```http
POST http://localhost:8000/api/data/books/
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "isbn": "9780132350884",
    "category": "Software Engineering",
    "published_year": 2008,
    "pages": 464,
    "rating": 4.5,
    "available_copies": 3
}
```

### Step-by-Step Execution

```
STEP 1: API Gateway Routes to Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: api_gateway/app/main.py
   Receives: POST /api/data/books/
   URL starts with "/api" → proxy router

📍 File: api_gateway/app/proxy.py (Line 93)
   Function: data_proxy(path="books/", request=...)
   Builds target: "http://localhost:8002/books/"
   
   IMPORTANT: The Authorization header is passed through!
   headers = {"Authorization": "Bearer eyJhbG...", "Content-Type": "application/json"}
   
   Calls: proxy_request(request, "http://localhost:8002/books/")
   → Sends POST with body + headers to Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Data Service Receives Request
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/main.py (Line 33)
   FastAPI receives: POST /books/
   Matches books_router with prefix="/books"

📍 File: services/data_service/app/routes/books.py (Line 17)
   Function: add_book(book_data: BookCreate, db: Session = Depends(get_db))
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Validate Request Body
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/schemas/book.py (Line 11-21)
   Class: BookCreate
   Pydantic validates:
   ✓ title: "Clean Code" → min_length=1, max_length=300 → Valid
   ✓ author: "Robert C. Martin" → min_length=1, max_length=200 → Valid
   ✓ isbn: "9780132350884" → max_length=13 → Valid
   ✓ category: "Software Engineering" → max_length=100 → Valid
   ✓ published_year: 2008 → ge=1000, le=2030 → Valid
   ✓ pages: 464 → ge=1 → Valid
   ✓ rating: 4.5 → ge=0, le=5 → Valid
   ✓ available_copies: 3 → ge=0 → Valid
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Create Book in Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 27)
   Calls: create_book(db, book_data)

📍 File: services/data_service/app/crud/book.py (Line 12-17)
   Function: create_book(db, book_data, user_id=None)
   
   Step 4a: Convert Pydantic model to SQLAlchemy model
   - book_data.model_dump() converts to dict:
     {"title": "Clean Code", "author": "Robert C. Martin", ...}
   - Creates: Book(**dict_data, created_by=None)

📍 File: services/data_service/app/models/book.py (Line 14-28)
   Book model instance created:
   - id: None (auto-generated)
   - title: "Clean Code"
   - author: "Robert C. Martin"
   - isbn: "9780132350884"
   - ... (all other fields)
   - created_at: auto (datetime.utcnow())
   - updated_at: auto (datetime.utcnow())

   Step 4b: Save to database
   - db.add(db_book)   → Stage INSERT
   - db.commit()       → Execute INSERT
   - db.refresh(db_book) → Get auto-generated ID

💾 PostgreSQL:
   INSERT INTO books (title, author, isbn, description, category,
                     published_year, pages, rating, available_copies,
                     created_at, updated_at, created_by)
   VALUES ('Clean Code', 'Robert C. Martin', '9780132350884', NULL,
           'Software Engineering', 2008, 464, 4.5, 3,
           '2024-01-01 00:00:00', '2024-01-01 00:00:00', NULL)
   RETURNING id;
   → id = 1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Build & Return Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 28)
   Returns the new_book object

📍 File: services/data_service/app/schemas/book.py (Line 39-53)
   FastAPI uses BookResponse (response_model) to serialize:
   - Only includes fields defined in BookResponse
   - from_attributes=True allows reading from SQLAlchemy object
   
📍 Back through: Gateway/proxy.py → Client

   HTTP 201 Created
   {
       "id": 1,
       "title": "Clean Code",
       "author": "Robert C. Martin",
       "isbn": "9780132350884",
       "description": null,
       "category": "Software Engineering",
       "published_year": 2008,
       "pages": 464,
       "rating": 4.5,
       "available_copies": 3,
       "created_at": "2024-01-01T00:00:00",
       "updated_at": "2024-01-01T00:00:00"
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMPLETE PATH:
Client → Gateway/proxy.py → data_service/main.py → data_service/routes/books.py →
  → database.py (get session)
  → schemas/book.py (validate input)
  → crud/book.py → models/book.py (create model) → PostgreSQL (INSERT)
  → schemas/book.py (serialize response)
← Gateway/proxy.py ← Client
```

---

## 4. Get All Books (READ)

### What the User Sends

```http
GET http://localhost:8000/api/data/books/?category=Software+Engineering&search=Clean&skip=0&limit=10
```

### Step-by-Step Execution

```
STEP 1: Gateway → Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: api_gateway/app/proxy.py (Line 93)
   GET /api/data/books/?category=...&search=...
   → Forwards to: http://localhost:8002/books/?category=...&search=...
   Note: Query parameters are passed through automatically!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Data Service Handles Request
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 31-42)
   Function: list_books(db, skip=0, limit=10, 
                        category="Software Engineering", search="Clean")
   
   FastAPI automatically extracts Query parameters:
   - skip: 0 (validated: ge=0)
   - limit: 10 (validated: ge=1, le=100)
   - category: "Software Engineering"
   - search: "Clean"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Query Database with Filters
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 49)
   Calls: get_books(db, skip=0, limit=10, 
                    category="Software Engineering", search="Clean")

📍 File: services/data_service/app/crud/book.py (Line 25-44)
   Function: get_books(...)
   
   Builds query step by step:
   1. Start: query = db.query(Book)
      → SELECT * FROM books
   
   2. Category filter: query = query.filter(Book.category == "Software Engineering")
      → SELECT * FROM books WHERE category = 'Software Engineering'
   
   3. Search filter: query = query.filter(
         (Book.title.ilike("%Clean%")) | (Book.author.ilike("%Clean%"))
      )
      → SELECT * FROM books 
        WHERE category = 'Software Engineering'
        AND (title ILIKE '%Clean%' OR author ILIKE '%Clean%')
   
   4. Pagination: query.offset(0).limit(10).all()
      → ... OFFSET 0 LIMIT 10

💾 PostgreSQL executes final query, returns list of Book objects
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Serialize & Return
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/schemas/book.py (Line 39-53)
   response_model=list[BookResponse]
   Each Book object is serialized to JSON
   
   HTTP 200 OK
   [
       {
           "id": 1,
           "title": "Clean Code",
           "author": "Robert C. Martin",
           ...
       }
   ]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMPLETE PATH:
Client → Gateway/proxy.py → data_service/routes/books.py →
  → crud/book.py → PostgreSQL (SELECT with filters)
  → schemas/book.py (serialize list)
← Gateway/proxy.py ← Client
```

---

## 5. Get Single Book (READ by ID)

### What the User Sends

```http
GET http://localhost:8000/api/data/books/1
```

### Step-by-Step Execution

```
STEP 1: Gateway routes to Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py → http://localhost:8002/books/1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route matches path parameter
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 52)
   @router.get("/{book_id}")
   Function: get_single_book(book_id: int, db: Session)
   
   FastAPI extracts book_id=1 from URL path
   Validates it's an integer (if not → 422 error)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Query Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/crud/book.py (Line 20-22)
   Function: get_book(db, book_id=1)
   SQL: SELECT * FROM books WHERE id = 1 LIMIT 1

💾 PostgreSQL: Returns single Book row (or None)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Handle Result
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 55-56)
   
   IF book is None:
       raise HTTPException(status_code=404, detail="Book not found")
       → Client receives: HTTP 404 {"detail": "Book not found"}
   
   IF book exists:
       return book → Serialized via BookResponse → HTTP 200
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 6. Update a Book (UPDATE with Authentication)

### What the User Sends

```http
PUT http://localhost:8000/api/data/books/1
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...
Content-Type: application/json

{
    "title": "Clean Code: Updated Edition",
    "rating": 4.8
}
```

### Step-by-Step Execution

```
STEP 1: Gateway → Data Service (with auth header passed through)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: api_gateway/app/proxy.py (Line 93)
   PUT /api/data/books/1 → http://localhost:8002/books/1
   Headers: Authorization is forwarded to Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Data Service Receives Update Request
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 59)
   @router.put("/{book_id}")
   Function: modify_book(book_id: int, book_data: BookUpdate, db: Session)
   
   book_id = 1 (from URL path)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Validate Partial Update Data
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/schemas/book.py (Line 24-35)
   Class: BookUpdate (all fields Optional!)
   Pydantic validates only the fields that were sent:
   ✓ title: "Clean Code: Updated Edition" → Valid (max 300 chars)
   ✓ rating: 4.8 → Valid (0-5 range)
   
   Fields NOT sent (author, isbn, etc.) = None → Won't be updated
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Find & Update Book
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 61)
   Calls: update_book(db, book_id=1, book_data)

📍 File: services/data_service/app/crud/book.py (Line 47-60)
   Function: update_book(db, book_id, book_data)
   
   Step 4a: Find the book
   SQL: SELECT * FROM books WHERE id = 1
   → Found! (or None → return None → route returns 404)
   
   Step 4b: Apply only provided fields
   update_data = book_data.model_dump(exclude_unset=True)
   → {"title": "Clean Code: Updated Edition", "rating": 4.8}
   
   NOTE: exclude_unset=True means only fields explicitly sent by client
         Fields not in the request body are IGNORED (not set to None)
   
   Step 4c: Update each field
   for field, value in update_data.items():
       setattr(db_book, field, value)
   → db_book.title = "Clean Code: Updated Edition"
   → db_book.rating = 4.8
   
   Step 4d: Save changes
   db.commit()
   db.refresh(db_book)

💾 PostgreSQL:
   UPDATE books 
   SET title = 'Clean Code: Updated Edition', 
       rating = 4.8,
       updated_at = NOW()
   WHERE id = 1;
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Return Updated Book
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 200 OK
   {
       "id": 1,
       "title": "Clean Code: Updated Edition",  ← CHANGED
       "author": "Robert C. Martin",            ← UNCHANGED
       "isbn": "9780132350884",                 ← UNCHANGED
       "rating": 4.8,                           ← CHANGED
       "updated_at": "2024-01-01T01:00:00"      ← AUTO-UPDATED
       ...
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMPLETE PATH:
Client → Gateway/proxy.py → data_service/routes/books.py →
  → schemas/book.py (validate partial input)
  → crud/book.py → PostgreSQL (SELECT then UPDATE)
  → schemas/book.py (serialize response)
← Gateway/proxy.py ← Client
```

---

## 7. Delete a Book (DELETE with Authentication)

### What the User Sends

```http
DELETE http://localhost:8000/api/data/books/1
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...
```

### Step-by-Step Execution

```
STEP 1: Gateway → Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py → DELETE http://localhost:8002/books/1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route Handler
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/books.py (Line 67)
   @router.delete("/{book_id}", status_code=204)
   Function: remove_book(book_id: int, db: Session)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Delete from Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/crud/book.py (Line 63-69)
   Function: delete_book(db, book_id=1)
   
   Step 3a: Find the book
   SQL: SELECT * FROM books WHERE id = 1
   → Found! (or None → return False → route returns 404)
   
   Step 3b: Delete it
   db.delete(db_book)
   db.commit()

💾 PostgreSQL:
   DELETE FROM books WHERE id = 1;
   → 1 row deleted
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Return Empty Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 204 No Content
   (Empty body - 204 means "success, nothing to return")

COMPLETE PATH:
Client → Gateway/proxy.py → data_service/routes/books.py →
  → crud/book.py → PostgreSQL (SELECT then DELETE)
← Gateway/proxy.py ← Client (HTTP 204)
```

---

## 8. Store JSON Document (CREATE)

### What the User Sends

```http
POST http://localhost:8000/api/data/documents/
Content-Type: application/json

{
    "document_key": "user-preferences-001",
    "data": {
        "theme": "dark",
        "language": "en",
        "notifications": {
            "email": true,
            "push": false
        },
        "favorites": ["Clean Code", "Design Patterns"]
    },
    "description": "User preferences for John",
    "category": "preferences"
}
```

### Step-by-Step Execution

```
STEP 1: Gateway → Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py (Line 93)
   POST /api/data/documents/ → http://localhost:8002/documents/
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route Handler
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/documents.py (Line 36)
   Function: store_json_document(doc_data: DocumentCreate, db: Session)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Validate Input
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/schemas/document.py (Line 13-25)
   Class: DocumentCreate
   ✓ document_key: "user-preferences-001" → length 1-255, valid
   ✓ data: {complex nested JSON} → Any type, valid (accepts ANYTHING)
   ✓ description: "User preferences for John" → Optional, valid
   ✓ category: "preferences" → max 100 chars, valid
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Check for Duplicate Key
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/documents.py (Line 54-58)
   Calls: get_document_by_key(db, "user-preferences-001")

📍 File: services/data_service/app/crud/document.py (Line 34-35)
   SQL: SELECT * FROM json_documents WHERE document_key = 'user-preferences-001'

💾 PostgreSQL: Returns None (no existing document with this key)
   → Continue (if exists → 409 Conflict)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Store Document in PostgreSQL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/documents.py (Line 62)
   Calls: store_document(db, doc_data)

📍 File: services/data_service/app/crud/document.py (Line 14-29)
   Function: store_document(db, doc_data, user_id=None)
   
   Creates JsonDocument instance:
📍 File: services/data_service/app/models/document.py (Line 31-44)
   - document_key: "user-preferences-001"
   - data: {"theme": "dark", ...}  ← Stored as JSONB in PostgreSQL!
   - description: "User preferences for John"
   - category: "preferences"
   - version: 1 (default)
   - created_at: auto
   
   Saves to database:
   db.add(db_doc)
   db.commit()
   db.refresh(db_doc)

💾 PostgreSQL:
   INSERT INTO json_documents (document_key, data, description, category, version, created_at)
   VALUES (
       'user-preferences-001',
       '{"theme":"dark","language":"en","notifications":{"email":true,"push":false},"favorites":["Clean Code","Design Patterns"]}'::jsonb,
       'User preferences for John',
       'preferences',
       1,
       NOW()
   )
   RETURNING id;
   → id = 1
   
   NOTE: PostgreSQL stores the JSON in binary format (JSONB)
         This allows querying INSIDE the JSON later!
         Example: SELECT * FROM json_documents WHERE data->>'theme' = 'dark'
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 6: Return Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 201 Created
   {
       "id": 1,
       "document_key": "user-preferences-001",
       "data": {
           "theme": "dark",
           "language": "en",
           "notifications": {"email": true, "push": false},
           "favorites": ["Clean Code", "Design Patterns"]
       },
       "description": "User preferences for John",
       "category": "preferences",
       "version": 1,
       "created_by": null,
       "created_at": "2024-01-01T00:00:00",
       "updated_at": "2024-01-01T00:00:00"
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 9. Retrieve JSON Document (READ)

### What the User Sends

```http
GET http://localhost:8000/api/data/documents/key/user-preferences-001
```

### Step-by-Step Execution

```
STEP 1: Gateway → Data Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py
   GET /api/data/documents/key/user-preferences-001
   → http://localhost:8002/documents/key/user-preferences-001
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route Handles Request
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/routes/documents.py (Line 72)
   @router.get("/key/{document_key}")
   Function: get_json_by_key(document_key="user-preferences-001", db=...)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Query Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/data_service/app/crud/document.py (Line 34-35)
   SQL: SELECT * FROM json_documents WHERE document_key = 'user-preferences-001'

💾 PostgreSQL: Returns the row with JSONB data intact
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Return Full Document
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 200 OK
   {
       "id": 1,
       "document_key": "user-preferences-001",
       "data": {
           "theme": "dark",
           "language": "en",
           "notifications": {"email": true, "push": false},
           "favorites": ["Clean Code", "Design Patterns"]
       },
       ...
   }
   
   The JSON data comes back exactly as stored - nested objects, arrays, everything!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 10. Upload File to S3 (CREATE)

### What the User Sends

```http
POST http://localhost:8000/api/storage/files/upload?folder=documents
Content-Type: multipart/form-data

[Binary file content: report.pdf]
```

### Step-by-Step Execution

```
STEP 1: Gateway → Storage Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: api_gateway/app/proxy.py (Line 101)
   POST /api/storage/files/upload?folder=documents
   → http://localhost:8003/files/upload?folder=documents
   
   Note: File content (binary) is forwarded in the request body
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Storage Service Receives File
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/files.py (Line 22)
   @router.post("/upload")
   Function: upload_file(file: UploadFile, folder: str = "uploads")
   
   FastAPI handles multipart parsing automatically:
   - file.filename = "report.pdf"
   - file.content_type = "application/pdf"
   - file.read() = <binary bytes>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Validate File Size
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/files.py (Line 35-41)
   content = await file.read()   → Read all bytes into memory
   max_size = 50 * 1024 * 1024   → 50MB limit
   
   len(content) = 245760 (240KB) < 52428800 (50MB)
   ✓ File size is OK
   
   (If too large → 413 Request Entity Too Large)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Generate Unique S3 Key
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/files.py (Line 44-46)
   timestamp = "20240101_120000"
   safe_filename = "report.pdf"  (spaces → underscores)
   file_key = "documents/20240101_120000_report.pdf"
   
   WHY unique key? Prevents overwriting existing files!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Upload to S3
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/files.py (Line 49)
   Calls: s3_client.upload_file(content, file_key, content_type, metadata)

📍 File: services/storage_service/app/s3_client.py (Line 70-97)
   Function: upload_file(file_content, file_key, content_type, metadata)
   
   Step 5a: Prepare upload parameters
   extra_args = {
       "ContentType": "application/pdf",
       "Metadata": {"original_filename": "report.pdf"}
   }
   
   Step 5b: Call AWS S3 SDK
   self.s3_client.put_object(
       Bucket="cloud-library-storage",
       Key="documents/20240101_120000_report.pdf",
       Body=<245760 bytes>,
       ContentType="application/pdf",
       Metadata={"original_filename": "report.pdf"}
   )

☁️ AWS S3: Stores the file in the bucket
   Bucket: cloud-library-storage
   Path:   documents/20240101_120000_report.pdf
   Size:   240 KB
   Type:   application/pdf
   
   Step 5c: Return upload details
   return {
       "key": "documents/20240101_120000_report.pdf",
       "bucket": "cloud-library-storage",
       "size_bytes": 245760,
       "content_type": "application/pdf",
       "url": "https://cloud-library-storage.s3.us-east-1.amazonaws.com/documents/20240101_120000_report.pdf",
       "uploaded_at": "2024-01-01T12:00:00"
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 6: Lambda Triggered (Asynchronous - happens in background!)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: aws_lambda/file_processor/handler.py
   
   S3 sends event notification to Lambda:
   event = {
       "Records": [{
           "s3": {
               "bucket": {"name": "cloud-library-storage"},
               "object": {"key": "documents/20240101_120000_report.pdf", "size": 245760}
           }
       }]
   }
   
   Lambda executes:
   1. Downloads file metadata from S3
   2. Categorizes file (extension "pdf" → category "document")
   3. Stores metadata JSON in the json bucket:
      Bucket: cloud-library-json-data
      Key: metadata/documents_20240101_120000_report.pdf_metadata.json
      Content: {"file_key": "...", "size_bytes": 245760, "file_category": "document", ...}
   
   NOTE: This happens AFTER the response is already sent to the client!
         The client doesn't wait for Lambda to finish.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 7: Client Receives Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 201 Created
   {
       "key": "documents/20240101_120000_report.pdf",
       "bucket": "cloud-library-storage",
       "size_bytes": 245760,
       "content_type": "application/pdf",
       "url": "https://cloud-library-storage.s3.us-east-1.amazonaws.com/documents/20240101_120000_report.pdf",
       "uploaded_at": "2024-01-01T12:00:00"
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMPLETE PATH:
Client → Gateway/proxy.py → storage_service/routes/files.py →
  → (validate file size)
  → (generate unique key)
  → s3_client.py → AWS S3 (PUT object)
← Gateway/proxy.py ← Client

BACKGROUND (async):
AWS S3 → Lambda/file_processor/handler.py → AWS S3 (store metadata)
```

---

## 11. Download File from S3 (READ)

### What the User Sends

```http
GET http://localhost:8000/api/storage/files/download/documents/20240101_120000_report.pdf
```

### Step-by-Step Execution

```
STEP 1: Gateway → Storage Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py
   → http://localhost:8003/files/download/documents/20240101_120000_report.pdf
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route Handler
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/files.py (Line 60)
   @router.get("/download/{file_key:path}")
   Function: download_file(file_key="documents/20240101_120000_report.pdf")
   
   NOTE: {file_key:path} captures everything including slashes!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Download from S3
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/s3_client.py (Line 100-120)
   Function: download_file("documents/20240101_120000_report.pdf")
   
   self.s3_client.get_object(
       Bucket="cloud-library-storage",
       Key="documents/20240101_120000_report.pdf"
   )

☁️ AWS S3: Returns file bytes + metadata
   - Body: <StreamingBody with 245760 bytes>
   - ContentType: "application/pdf"
   - ContentLength: 245760
   - LastModified: datetime(2024, 1, 1)
   
   response["Body"].read() → <245760 bytes of PDF data>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Stream Response to Client
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/files.py (Line 72-79)
   Returns StreamingResponse:
   - Wraps bytes in io.BytesIO (in-memory file-like object)
   - Sets Content-Type: "application/pdf"
   - Sets Content-Disposition: attachment; filename="20240101_120000_report.pdf"
   - Sets Content-Length: 245760
   
   Client receives: The PDF file downloads directly!
   
   HTTP 200 OK
   Content-Type: application/pdf
   Content-Disposition: attachment; filename="20240101_120000_report.pdf"
   Content-Length: 245760
   
   <binary PDF data>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 12. Store JSON in S3 (CREATE)

### What the User Sends

```http
POST http://localhost:8000/api/storage/json/store
Content-Type: application/json

{
    "key": "analytics/daily-report-2024-01-01",
    "data": {
        "total_users": 150,
        "active_today": 42,
        "books_borrowed": 18,
        "popular_categories": ["Fiction", "Science", "Technology"],
        "hourly_activity": [5, 3, 1, 0, 0, 2, 8, 15, 22, 30, 28, 25]
    },
    "metadata": {"generated_by": "analytics-cron", "version": "2.1"}
}
```

### Step-by-Step Execution

```
STEP 1: Gateway → Storage Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py (Line 101)
   POST /api/storage/json/store → http://localhost:8003/json/store
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Validate Input
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/json_storage.py (Line 33)
   Function: store_json_data(request: JsonStoreRequest)

📍 File: services/storage_service/app/schemas/file.py (Line 47-50)
   Class: JsonStoreRequest
   ✓ key: "analytics/daily-report-2024-01-01" → length 1-255, valid
   ✓ data: {complex JSON} → Any type, valid
   ✓ metadata: {"generated_by": ..., "version": ...} → Optional dict, valid
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Store in S3 as JSON File
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/storage_service/app/routes/json_storage.py (Line 49)
   Calls: s3_client.store_json(key, data, metadata)

📍 File: services/storage_service/app/s3_client.py (Line 171-200)
   Function: store_json(key, data, metadata)
   
   Step 3a: Convert Python dict to JSON bytes
   json_bytes = json.dumps(data, indent=2).encode("utf-8")
   → Converts the dict to a nicely formatted JSON string
   → Then encodes as UTF-8 bytes
   → Result: b'{\n  "total_users": 150,\n  "active_today": 42,\n...'
   
   Step 3b: Upload to S3 JSON bucket
   self.s3_client.put_object(
       Bucket="cloud-library-json-data",           ← JSON-specific bucket
       Key="analytics/daily-report-2024-01-01.json",  ← .json appended
       Body=<json_bytes>,
       ContentType="application/json",
       Metadata={"generated_by": "analytics-cron", "version": "2.1"}
   )

☁️ AWS S3: File stored
   Bucket: cloud-library-json-data
   Path:   analytics/daily-report-2024-01-01.json
   Size:   ~350 bytes
   Type:   application/json
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Return Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 201 Created
   {
       "key": "analytics/daily-report-2024-01-01",
       "bucket": "cloud-library-json-data",
       "size_bytes": 350,
       "stored_at": "2024-01-01T12:00:00"
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMPARISON: JSON in PostgreSQL vs JSON in S3:

PostgreSQL (Data Service):                S3 (Storage Service):
- Stored in database table                - Stored as .json file in S3
- Queryable (WHERE data->>'key'=...)      - Can only get by key (no queries)
- Good for small, frequent access         - Good for large, infrequent access
- Limited by DB storage                   - Virtually unlimited storage
- Automatic backups with DB               - S3 has its own backup/versioning
- Version tracked in 'version' column     - S3 versioning (if enabled)
```

---

## 13. Update User Role (UPDATE - Admin Only)

### What the User Sends

```http
PUT http://localhost:8000/api/auth/roles/update
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...  (ADMIN's token!)
Content-Type: application/json

{
    "user_id": 2,
    "new_role": "librarian"
}
```

### Step-by-Step Execution

```
STEP 1: Gateway → Auth Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py (Line 85)
   PUT /api/auth/roles/update → http://localhost:8001/auth/roles/update
   Authorization header passed through
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route Handler with Authentication
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 209)
   Function: update_role(
       role_update: UserRoleUpdate,
       credentials: HTTPAuthorizationCredentials = Depends(security),
       db: Session = Depends(get_db)
   )
   
   DEPENDENCY: Depends(security) = HTTPBearer()
   This extracts "Bearer eyJhbGci..." from Authorization header
   credentials.credentials = "eyJhbGci..." (just the token part)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Verify Requesting User is Admin
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 217)
   Calls: verify_token(credentials.credentials)

📍 File: services/auth_service/app/security/jwt_handler.py (Line 82-101)
   Function: verify_token("eyJhbGci...")
   
   Step 3a: Decode the JWT
   jwt.decode(token, secret_key, algorithms=["HS256"])
   
   Inside jwt.decode():
   1. Split token: header.payload.signature
   2. Decode header: {"alg": "HS256", "typ": "JWT"}
   3. Decode payload: {"user_id": 1, "email": "admin@example.com", 
                       "role": "admin", "exp": 1704110400, "type": "access"}
   4. Verify signature: HMAC-SHA256(header+payload, secret_key) == signature? ✓
   5. Check expiration: exp > now? ✓ (not expired)
   
   Returns: {"user_id": 1, "email": "admin@example.com", "role": "admin", ...}

📍 Back to routes/auth.py (Line 220)
   payload.get("role") = "admin"
   "admin" != "admin" → FALSE... wait: "admin" == "admin" → No error!
   
   (If role was NOT "admin" → 403 "Only administrators can modify user roles")
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Update Target User's Role
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 227)
   Calls: update_user_role(db, user_id=2, new_role=UserRole.LIBRARIAN)

📍 File: services/auth_service/app/crud/user.py (Line 65-72)
   Function: update_user_role(db, user_id=2, new_role=LIBRARIAN)
   
   SQL: SELECT * FROM users WHERE id = 2
   → Found user (or None → 404)
   
   user.role = UserRole.LIBRARIAN
   user.updated_at = datetime.utcnow()
   db.commit()
   db.refresh(user)

💾 PostgreSQL:
   UPDATE users SET role = 'librarian', updated_at = NOW() WHERE id = 2;
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Get New Permissions for Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 231)
   Calls: get_role_permissions("librarian")

📍 File: services/auth_service/app/security/iam_roles.py (Line 121-123)
   Looks up ROLE_PERMISSIONS["librarian"]
   Returns: ["user:read", "book:create", "book:read", "book:update", 
             "book:delete", "file:upload", "file:download", "file:list",
             "json:store", "json:read", "system:health"]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 6: Return Response
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   HTTP 200 OK
   {
       "message": "Role updated to 'librarian' for user john_doe",
       "user": {
           "id": 2,
           "email": "john@example.com",
           "username": "john_doe",
           "role": "librarian",  ← CHANGED from "member"
           ...
       },
       "permissions": [
           "user:read",
           "book:create",
           "book:read",
           "book:update",
           "book:delete",
           "file:upload",
           "file:download",
           "file:list",
           "json:store",
           "json:read",
           "system:health"
       ]
   }
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

AUTHORIZATION CHECK SUMMARY:
1. Token extracted from header
2. Token decoded & verified (not expired, valid signature)
3. Role extracted from token → "admin"
4. Admin check passes → Operation allowed
5. If role was "member" → 403 Forbidden immediately

COMPLETE PATH:
Client → Gateway/proxy.py → auth_service/routes/auth.py →
  → security/jwt_handler.py (verify token, extract role)
  → CHECK: Is role == "admin"? YES → continue
  → crud/user.py → PostgreSQL (UPDATE role)
  → security/iam_roles.py (get new permissions list)
← Gateway/proxy.py ← Client
```

---

## 14. Token Refresh Flow

### What the User Sends

```http
POST http://localhost:8000/api/auth/refresh
Content-Type: application/json

{
    "refresh_token": "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoxLCJ0eXBlIjoicmVmcmVzaCIsImV4cCI6MTcwNDcxMTIwMH0.xyz"
}
```

### When Does This Happen?

```
Timeline:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
12:00 PM  → User logs in
            Gets: access_token (expires 12:30 PM)
                  refresh_token (expires Jan 8th)

12:25 PM  → User makes requests normally (access_token valid)

12:31 PM  → User makes request → 401 "Token expired"!
            Client uses refresh_token to get NEW access_token

12:31 PM  → POST /auth/refresh with refresh_token
            Gets: NEW access_token (expires 1:01 PM)
                  NEW refresh_token (expires Jan 8th)

1:00 PM   → Continue using new access_token...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step-by-Step Execution

```
STEP 1: Gateway → Auth Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 api_gateway/proxy.py → http://localhost:8001/auth/refresh
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 2: Route Handler
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 177)
   Function: refresh_access_token(token_data: TokenRefresh, db: Session)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: Verify Refresh Token
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/security/jwt_handler.py (Line 82-101)
   verify_token(refresh_token)
   
   Decodes token → payload = {
       "user_id": 1,
       "email": "john@example.com",
       "role": "member",
       "type": "refresh",    ← IMPORTANT: Must be "refresh" type!
       "exp": 1704711200     ← Must not be expired
   }
   
   CHECK: payload["type"] == "refresh"? ✓
   (If "access" token provided → 401 "Invalid token type")
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4: Get Fresh User Data
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 File: services/auth_service/app/routes/auth.py (Line 193)
   WHY? The user's role might have changed since the token was issued!
   
   Calls: get_user_by_id(db, user_id=1)
   SQL: SELECT * FROM users WHERE id = 1
   
   Checks:
   - User exists? ✓
   - User is active? ✓ (might have been deactivated)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 5: Generate NEW Tokens
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 security/jwt_handler.py
   New access token with CURRENT role (in case admin changed it)
   New refresh token (rotates for security)
   
   Returns both new tokens + user info
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   HTTP 200 OK
   {
       "access_token": "eyJ...(NEW)...",
       "refresh_token": "eyJ...(NEW)...",
       "token_type": "bearer",
       "expires_in": 1800,
       "user": { ... current user data ... }
   }
```

---

## 15. Complete File-to-File Map

### Visual Map: Which File Calls Which

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT REQUEST                                     │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ api_gateway/app/main.py                                                      │
│   - Receives ALL requests on port 8000                                       │
│   - Routes to proxy router                                                   │
└─────────────────────────────────────┬───────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ api_gateway/app/proxy.py                                                     │
│   - /api/auth/*    → http://localhost:8001/auth/*                            │
│   - /api/data/*    → http://localhost:8002/*                                 │
│   - /api/storage/* → http://localhost:8003/*                                 │
└───────────┬──────────────────────┬─────────────────────────┬────────────────┘
            │                      │                         │
    ┌───────▼───────┐     ┌───────▼───────┐        ┌───────▼───────┐
    │  AUTH (8001)  │     │  DATA (8002)  │        │ STORAGE(8003) │
    └───────┬───────┘     └───────┬───────┘        └───────┬───────┘
            │                      │                         │
            ▼                      ▼                         ▼
┌─────────────────────┐ ┌─────────────────────┐  ┌─────────────────────────┐
│ auth/main.py        │ │ data/main.py        │  │ storage/main.py         │
│ → routes/auth.py    │ │ → routes/books.py   │  │ → routes/files.py       │
│                     │ │ → routes/documents.py│  │ → routes/json_storage.py│
└──────────┬──────────┘ └──────────┬──────────┘  └──────────┬──────────────┘
           │                       │                         │
           ▼                       ▼                         ▼
┌─────────────────────┐ ┌─────────────────────┐  ┌─────────────────────────┐
│ schemas/user.py     │ │ schemas/book.py     │  │ schemas/file.py         │
│ (validate input)    │ │ schemas/document.py │  │ (validate input)        │
└──────────┬──────────┘ │ (validate input)    │  └──────────┬──────────────┘
           │            └──────────┬──────────┘             │
           ▼                       ▼                         ▼
┌─────────────────────┐ ┌─────────────────────┐  ┌─────────────────────────┐
│ security/           │ │ crud/book.py        │  │ s3_client.py            │
│ ├─jwt_handler.py    │ │ crud/document.py    │  │ (AWS S3 operations)     │
│ ├─password.py       │ │ (DB operations)     │  │                         │
│ └─iam_roles.py      │ │                     │  │                         │
└──────────┬──────────┘ └──────────┬──────────┘  └──────────┬──────────────┘
           │                       │                         │
           ▼                       ▼                         ▼
┌─────────────────────┐ ┌─────────────────────┐  ┌─────────────────────────┐
│ crud/user.py        │ │ models/book.py      │  │ AWS S3 Bucket           │
│ (DB operations)     │ │ models/document.py  │  │ (cloud storage)         │
└──────────┬──────────┘ │ (table definitions) │  └──────────┬──────────────┘
           │            └──────────┬──────────┘             │
           ▼                       ▼                         ▼
┌─────────────────────┐ ┌─────────────────────┐  ┌─────────────────────────┐
│ models/user.py      │ │     PostgreSQL      │  │   AWS Lambda            │
│ (table definition)  │ │   (actual database) │  │ (triggered by S3 event) │
└──────────┬──────────┘ └─────────────────────┘  └─────────────────────────┘
           │
           ▼
┌─────────────────────┐
│    PostgreSQL       │
│  (users table)      │
└─────────────────────┘
```

### Summary: Request Lifecycle for Every CRUD Operation

```
CREATE (POST):
  Client → Gateway → Service/routes → schemas (validate) → crud (create) → model → DB (INSERT)
  
READ (GET):
  Client → Gateway → Service/routes → crud (query) → DB (SELECT) → schemas (serialize)

UPDATE (PUT):
  Client → Gateway → Service/routes → schemas (validate partial) → crud (find + update) → DB (UPDATE)

DELETE (DELETE):
  Client → Gateway → Service/routes → crud (find + delete) → DB (DELETE)

WITH AUTH:
  Client → Gateway → Service/routes → security/jwt_handler (verify token) →
    → security/iam_roles (check permission) → [proceed with CRUD above]
```

### Error Response Reference

| Status Code | When It Happens | Example |
|-------------|-----------------|---------|
| 200 OK | Successful GET, PUT, POST (login) | Book returned |
| 201 Created | Successful POST (create) | Book created |
| 204 No Content | Successful DELETE | Book deleted |
| 400 Bad Request | Invalid request format | Malformed JSON |
| 401 Unauthorized | Missing/invalid/expired token | Token expired |
| 403 Forbidden | Valid token but insufficient role | Member tries admin action |
| 404 Not Found | Resource doesn't exist | Book ID 999 |
| 409 Conflict | Duplicate resource | Email already registered |
| 413 Too Large | File exceeds size limit | 100MB file upload |
| 422 Unprocessable | Validation failed | Invalid email format |
| 500 Server Error | Unexpected server failure | Database crash |
| 503 Unavailable | Backend service down | Auth service unreachable |

---

## Quick Reference: curl Commands for All Operations

```bash
# ═══════════════════════════════════════════════════
# 1. REGISTER
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","username":"john_doe","password":"SecurePass123!","full_name":"John Doe"}'

# ═══════════════════════════════════════════════════
# 2. LOGIN (save the access_token!)
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"SecurePass123!"}'

# ═══════════════════════════════════════════════════
# 3. CREATE BOOK (use token from login)
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/data/books/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{"title":"Clean Code","author":"Robert Martin","category":"Engineering"}'

# ═══════════════════════════════════════════════════
# 4. GET ALL BOOKS (with search)
# ═══════════════════════════════════════════════════
curl "http://localhost:8000/api/data/books/?search=Clean&limit=10"

# ═══════════════════════════════════════════════════
# 5. GET SINGLE BOOK
# ═══════════════════════════════════════════════════
curl http://localhost:8000/api/data/books/1

# ═══════════════════════════════════════════════════
# 6. UPDATE BOOK
# ═══════════════════════════════════════════════════
curl -X PUT http://localhost:8000/api/data/books/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{"title":"Clean Code: 2nd Edition","rating":4.9}'

# ═══════════════════════════════════════════════════
# 7. DELETE BOOK
# ═══════════════════════════════════════════════════
curl -X DELETE http://localhost:8000/api/data/books/1 \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"

# ═══════════════════════════════════════════════════
# 8. STORE JSON DOCUMENT (PostgreSQL)
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/data/documents/ \
  -H "Content-Type: application/json" \
  -d '{"document_key":"my-config","data":{"theme":"dark","lang":"en"},"category":"config"}'

# ═══════════════════════════════════════════════════
# 9. GET JSON DOCUMENT
# ═══════════════════════════════════════════════════
curl http://localhost:8000/api/data/documents/key/my-config

# ═══════════════════════════════════════════════════
# 10. STORE JSON IN S3
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/storage/json/store \
  -H "Content-Type: application/json" \
  -d '{"key":"reports/jan-2024","data":{"users":150,"revenue":5000}}'

# ═══════════════════════════════════════════════════
# 11. RETRIEVE JSON FROM S3
# ═══════════════════════════════════════════════════
curl http://localhost:8000/api/storage/json/retrieve/reports/jan-2024

# ═══════════════════════════════════════════════════
# 12. UPLOAD FILE
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/storage/files/upload?folder=docs \
  -F "file=@./my_document.pdf"

# ═══════════════════════════════════════════════════
# 13. DOWNLOAD FILE
# ═══════════════════════════════════════════════════
curl -o downloaded.pdf http://localhost:8000/api/storage/files/download/docs/20240101_my_document.pdf

# ═══════════════════════════════════════════════════
# 14. REFRESH TOKEN
# ═══════════════════════════════════════════════════
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token":"YOUR_REFRESH_TOKEN_HERE"}'

# ═══════════════════════════════════════════════════
# 15. UPDATE USER ROLE (Admin only!)
# ═══════════════════════════════════════════════════
curl -X PUT http://localhost:8000/api/auth/roles/update \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ADMIN_TOKEN_HERE" \
  -d '{"user_id":2,"new_role":"librarian"}'

# ═══════════════════════════════════════════════════
# 16. CHECK ALL SERVICES HEALTH
# ═══════════════════════════════════════════════════
curl http://localhost:8000/api/services/health
```

---

*End of CRUD Flow Documentation*
