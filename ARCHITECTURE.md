# Architecture Deep Dive

## For Complete Beginners & Interview Preparation

---

## Table of Contents

1. [What is Microservice Architecture?](#1-what-is-microservice-architecture)
2. [Why Microservices Over Monolith?](#2-why-microservices-over-monolith)
3. [Our System Design](#3-our-system-design)
4. [How Each Service Works](#4-how-each-service-works)
5. [How Services Communicate](#5-how-services-communicate)
6. [Authentication Flow (JWT)](#6-authentication-flow-jwt)
7. [IAM Roles Explained](#7-iam-roles-explained)
8. [AWS Integration](#8-aws-integration)
9. [Data Flow Diagrams](#9-data-flow-diagrams)
10. [Interview Q&A](#10-interview-qa)

---

## 1. What is Microservice Architecture?

### Simple Explanation

Imagine a **restaurant**:

**Monolith (Traditional):** One chef does everything — takes orders, cooks, serves, cleans, handles payments. If the chef is sick, the whole restaurant closes.

**Microservices (Our Approach):** Separate staff for each task:
- **Host** (API Gateway) → Greets customers, assigns tables
- **Waiter** (Auth Service) → Verifies reservations, takes orders
- **Kitchen** (Data Service) → Cooks food (processes data)
- **Pantry** (Storage Service) → Stores ingredients (stores files)
- **Dishwasher** (Lambda) → Runs only when needed, then stops

Each person works independently. If the dishwasher is absent, the kitchen still works!

### Technical Definition

Microservices = An architectural pattern where an application is built as a collection of small, independent services that:
- Run in their own process
- Communicate via APIs (usually HTTP/REST)
- Can be deployed independently
- Can use different technologies
- Own their own data

---

## 2. Why Microservices Over Monolith?

| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| **Deployment** | Deploy entire app for any change | Deploy only the changed service |
| **Scaling** | Scale entire app | Scale only busy services |
| **Technology** | One tech stack for all | Different tech per service |
| **Team Size** | Large teams, complex coordination | Small teams own their service |
| **Failure** | One bug can crash everything | One service fails, others continue |
| **Complexity** | Simple to start, hard to maintain | Complex to start, easier to maintain |

### When to Use Microservices?

✅ **Good for:** Large applications, multiple teams, high traffic, different scaling needs  
❌ **Bad for:** Small projects, startups with 1-3 developers, MVPs

---

## 3. Our System Design

```
                    ┌─────────────────────────────────────────────────────────┐
                    │                      CLIENTS                             │
                    │  (Web App, Mobile App, Postman, curl)                    │
                    └─────────────────────────┬───────────────────────────────┘
                                              │
                                              ▼
                    ┌─────────────────────────────────────────────────────────┐
                    │               API GATEWAY (Port 8000)                    │
                    │                                                         │
                    │  • Single entry point for all requests                  │
                    │  • Routes to correct service                            │
                    │  • Centralized logging                                  │
                    │  • Health checking                                      │
                    └────────┬──────────────────┬──────────────────┬──────────┘
                             │                  │                  │
                    /api/auth/*         /api/data/*        /api/storage/*
                             │                  │                  │
                             ▼                  ▼                  ▼
          ┌──────────────────────┐  ┌──────────────────┐  ┌──────────────────────┐
          │  AUTH SERVICE (8001) │  │ DATA SERVICE(8002)│  │STORAGE SERVICE (8003)│
          │                      │  │                  │  │                      │
          │ • User Registration  │  │ • Book CRUD      │  │ • File Upload/Dl     │
          │ • Login (JWT)        │  │ • JSON Documents │  │ • JSON in S3         │
          │ • Token Verification │  │ • Search         │  │ • Pre-signed URLs    │
          │ • Role Management    │  │ • PostgreSQL     │  │ • Lambda triggers    │
          └──────────┬───────────┘  └────────┬─────────┘  └──────────┬───────────┘
                     │                       │                       │
                     ▼                       ▼                       ▼
          ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────────┐
          │   PostgreSQL     │    │   PostgreSQL     │    │      AWS S3          │
          │   (users table)  │    │ (books, docs)    │    │  (file buckets)      │
          └──────────────────┘    └──────────────────┘    └──────────┬───────────┘
                                                                     │
                                                          ┌──────────▼───────────┐
                                                          │   AWS Lambda         │
                                                          │  • File Processor    │
                                                          │  • Data Transformer  │
                                                          └──────────────────────┘
```

---

## 4. How Each Service Works

### 4.1 API Gateway

**Purpose:** Single entry point for all client requests.

**Real-world analogy:** A company's main reception desk. You don't go directly to departments; you go through reception first.

**How it works:**
1. Client sends request to `http://localhost:8000/api/data/books/`
2. Gateway reads the URL path
3. `/api/auth/*` → Forward to Auth Service (port 8001)
4. `/api/data/*` → Forward to Data Service (port 8002)
5. `/api/storage/*` → Forward to Storage Service (port 8003)
6. Gateway returns the response to the client

**Benefits:**
- Client only needs one URL
- Can add rate limiting, caching, logging centrally
- Can load-balance between multiple service instances

### 4.2 Auth Service

**Purpose:** Handle everything related to user identity.

**Components:**
- **Models** (`user.py`): Defines the users database table
- **Security/JWT** (`jwt_handler.py`): Creates and verifies tokens
- **Security/Password** (`password.py`): Hashes passwords with bcrypt
- **Security/IAM** (`iam_roles.py`): Role-based permissions
- **Routes** (`auth.py`): API endpoints

### 4.3 Data Service

**Purpose:** CRUD operations for books and JSON documents using PostgreSQL.

**Key Feature:** Stores JSON documents using PostgreSQL's JSONB column type, which allows:
- Storing any JSON structure
- Querying inside JSON (e.g., find documents where `data.theme = "dark"`)
- Indexing JSON fields for fast queries

### 4.4 Storage Service

**Purpose:** File and JSON storage using AWS S3.

**When to use S3 vs Database:**
| Use S3 | Use Database |
|--------|-------------|
| Large files (images, PDFs) | Small structured data |
| Cheap long-term storage | Frequent queries |
| Rarely accessed data | Need transactions |
| Static assets | Need complex joins |

---

## 5. How Services Communicate

### Synchronous Communication (HTTP/REST)

```
Client → Gateway → Service → Response → Gateway → Client
```

Each service exposes REST APIs. The gateway forwards HTTP requests.

### Example Flow: User borrows a book

```
1. Client: POST /api/auth/login → Gets JWT token
2. Client: GET /api/data/books/5 → Gets book info (with JWT in header)
3. Gateway: Forwards to Data Service with Authorization header
4. Data Service: Calls Auth Service to verify token
5. Data Service: Returns book data
6. Client receives book information
```

---

## 6. Authentication Flow (JWT)

### What is JWT?

JWT (JSON Web Token) is like a **digital passport**:

```
Your passport has:
1. Your info (name, photo, nationality)  →  JWT Payload (user_id, email, role)
2. Government stamp (proof it's real)     →  JWT Signature (cryptographic proof)
3. Expiration date                        →  "exp" field in the token
```

### JWT Structure

```
eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoxLCJlbWFpbCI6ImpvaG5AZXhhbXBsZS5jb20ifQ.signature
└──── Header ────────┘└──────────────── Payload ─────────────────────────────────────┘└── Sig ──┘
```

### Authentication Flow

```
┌────────┐          ┌──────────┐          ┌──────────────┐
│ Client │          │ Gateway  │          │ Auth Service │
└───┬────┘          └────┬─────┘          └──────┬───────┘
    │                    │                       │
    │ POST /api/auth/login                       │
    │ {email, password}  │                       │
    ├───────────────────►│                       │
    │                    │  Forward to auth      │
    │                    ├──────────────────────►│
    │                    │                       │ Verify password
    │                    │                       │ Generate JWT tokens
    │                    │  {access_token,       │
    │                    │   refresh_token}      │
    │                    │◄─────────────────────┤
    │  Response with     │                       │
    │  tokens            │                       │
    │◄───────────────────┤                       │
    │                    │                       │
    │ GET /api/data/books                        │
    │ Header: Bearer <token>                     │
    ├───────────────────►│                       │
    │                    │  Verify token         │
    │                    ├──────────────────────►│
    │                    │  {user_id, role}      │
    │                    │◄─────────────────────┤
    │                    │                       │
    │                    │  Forward to           │
    │                    │  Data Service         │
    │                    ├──────────┐            │
    │  Book data         │◄─────────┘            │
    │◄───────────────────┤                       │
```

### Token Refresh Flow

```
Access Token (30 min) ──expires──► Use Refresh Token ──► Get new Access Token
                                        │
                                        │ (If refresh token also expired)
                                        ▼
                                   Must log in again
```

---

## 7. IAM Roles Explained

### What is IAM?

IAM = Identity and Access Management

**Real-world analogy:** Key cards in an office building
- **Admin** badge → Opens ALL doors (server room, CEO office, everything)
- **Manager** badge → Opens most doors (offices, meeting rooms, not server room)
- **Employee** badge → Opens basic doors (your office, break room)
- **Visitor** badge → Opens lobby only

### Our Role Hierarchy

```
ADMIN (God mode)
  └── All permissions
  
LIBRARIAN (Content manager)
  ├── Read users
  ├── Full book management (CRUD)
  ├── Upload/download files
  ├── Store/read JSON
  └── View health status

MEMBER (Regular user)
  ├── Read users
  ├── Read books (not create/delete)
  ├── Upload/download files
  ├── Store/read JSON
  └── View health status

VIEWER (Read-only)
  ├── Read books
  ├── Download files
  ├── Read JSON
  └── View health status
```

### Permission Check Flow

```python
# When a user tries to create a book:
1. Extract role from JWT token → "member"
2. Look up permissions for "member" → [BOOK_READ, FILE_UPLOAD, ...]
3. Check if BOOK_CREATE is in the list → No!
4. Return 403 Forbidden: "Permission denied"
```

---

## 8. AWS Integration

### S3 (Simple Storage Service)

**What:** Object storage in the cloud (like a giant hard drive)

```
S3 Bucket: "cloud-library-storage"
├── uploads/
│   ├── 20240101_document.pdf
│   ├── 20240102_photo.jpg
│   └── 20240103_data.csv
└── processed/
    └── results.json

S3 Bucket: "cloud-library-json-data"  
├── config/
│   └── app-settings.json
├── analytics/
│   └── daily-report.json
└── metadata/
    └── file_metadata.json
```

### Lambda (Serverless Computing)

**What:** Code that runs only when triggered (no server to manage)

**Our Lambda Functions:**

1. **File Processor:**
   - Triggered when a file is uploaded to S3
   - Extracts metadata (size, type, etc.)
   - Stores metadata as JSON for indexing

2. **Data Transformer:**
   - Triggered by API call (from Storage Service)
   - Converts CSV → JSON
   - Transforms JSON structures
   - Aggregates multiple documents

### How Lambda Works

```
                    S3: File uploaded
                         │
                         ▼
              ┌──────────────────────┐
              │   AWS detects event  │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  Lambda cold start   │
              │  (load code, init)   │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  handler(event, ctx) │
              │  - Download file     │
              │  - Process it        │
              │  - Store result      │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  Lambda shuts down   │
              │  (no cost when idle) │
              └──────────────────────┘
```

---

## 9. Data Flow Diagrams

### Flow 1: User Registration

```
Client                Gateway              Auth Service           PostgreSQL
  │                     │                      │                      │
  │ POST /register      │                      │                      │
  │ {email,pass,name}   │                      │                      │
  ├────────────────────►│                      │                      │
  │                     │ Forward              │                      │
  │                     ├─────────────────────►│                      │
  │                     │                      │ Check email exists   │
  │                     │                      ├─────────────────────►│
  │                     │                      │ No duplicate         │
  │                     │                      │◄─────────────────────┤
  │                     │                      │                      │
  │                     │                      │ Hash password        │
  │                     │                      │ (bcrypt)             │
  │                     │                      │                      │
  │                     │                      │ INSERT user          │
  │                     │                      ├─────────────────────►│
  │                     │                      │ User created (id=1) │
  │                     │                      │◄─────────────────────┤
  │                     │                      │                      │
  │                     │                      │ Generate JWT         │
  │                     │ {access_token,       │                      │
  │                     │  refresh_token,      │                      │
  │                     │  user}               │                      │
  │                     │◄─────────────────────┤                      │
  │ 201 Created         │                      │                      │
  │◄────────────────────┤                      │                      │
```

### Flow 2: File Upload to S3

```
Client              Gateway          Storage Service          S3             Lambda
  │                   │                    │                  │                │
  │ POST /upload      │                    │                  │                │
  │ (file)            │                    │                  │                │
  ├──────────────────►│                    │                  │                │
  │                   │ Forward            │                  │                │
  │                   ├───────────────────►│                  │                │
  │                   │                    │ PutObject        │                │
  │                   │                    ├─────────────────►│                │
  │                   │                    │ Success          │                │
  │                   │                    │◄─────────────────┤                │
  │                   │                    │                  │                │
  │                   │ {key, url, size}   │                  │ S3 Event       │
  │                   │◄───────────────────┤                  ├───────────────►│
  │ 201 Created       │                    │                  │                │
  │◄──────────────────┤                    │                  │ Process file   │
  │                   │                    │                  │ Store metadata │
  │                   │                    │                  │◄───────────────┤
```

---

## 10. Interview Q&A

### Q: Why did you choose FastAPI over Flask?
**A:** FastAPI provides automatic API documentation (Swagger UI), built-in data validation with Pydantic, native async support, and is significantly faster than Flask due to its ASGI architecture. It's also more modern with type hints enforcement.

### Q: How does JWT authentication work in your system?
**A:** When a user logs in, the Auth Service verifies their credentials and generates two tokens: an access token (short-lived, 30 min) and a refresh token (long-lived, 7 days). For subsequent requests, the client includes the access token in the Authorization header. Other services validate the token by calling the Auth Service's `/verify` endpoint.

### Q: What happens if one microservice goes down?
**A:** Other services continue working. If the Auth Service is down, users can't login but existing tokens still work. If the Data Service is down, file storage still works. The API Gateway reports unhealthy services via its health check endpoint.

### Q: Why use S3 for JSON storage when you already have PostgreSQL?
**A:** They serve different purposes:
- **PostgreSQL:** For small, frequently queried JSON that needs indexing and transactions
- **S3:** For large JSON datasets, backups, archived data, and files that are rarely accessed but need cheap storage

### Q: How do IAM roles work in your system?
**A:** Each user has a role (admin, librarian, member, viewer). Each role maps to a set of permissions. Before any action, the system checks if the user's role includes the required permission. This is similar to AWS IAM where policies define what actions are allowed on which resources.

### Q: What is the API Gateway pattern?
**A:** The API Gateway is a single entry point for all client requests. It routes requests to the appropriate backend service, handles cross-cutting concerns (logging, rate limiting, auth), and provides a unified API to clients. Without it, clients would need to know the addresses of all services.

### Q: How do your Lambda functions integrate with the system?
**A:** Two integration patterns:
1. **Event-driven:** The File Processor Lambda triggers automatically when a file is uploaded to S3 (S3 event notification)
2. **Direct invocation:** The Data Transformer Lambda is called by the Storage Service when data conversion is needed

### Q: How would you scale this system?
**A:** Each service can be scaled independently:
- More Data Service instances behind a load balancer if there are many queries
- More Storage Service instances for high upload traffic
- Lambda scales automatically (AWS handles it)
- PostgreSQL can use read replicas for read-heavy workloads
