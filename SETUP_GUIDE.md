# Step-by-Step Setup Guide

## Complete Beginner's Guide to Running This Project

---

## Table of Contents

1. [Prerequisites (What You Need)](#1-prerequisites-what-you-need)
2. [Understanding the Basics](#2-understanding-the-basics)
3. [Method 1: Run with Docker (Recommended)](#3-method-1-run-with-docker-recommended)
4. [Method 2: Run Locally (Without Docker)](#4-method-2-run-locally-without-docker)
5. [Testing the APIs](#5-testing-the-apis)
6. [Understanding Each Component](#6-understanding-each-component)
7. [AWS Setup (For Cloud Deployment)](#7-aws-setup-for-cloud-deployment)
8. [Troubleshooting Common Issues](#8-troubleshooting-common-issues)
9. [Next Steps & Learning Path](#9-next-steps--learning-path)

---

## 1. Prerequisites (What You Need)

### Required Software

| Software | What it is | Download Link |
|----------|-----------|---------------|
| **Python 3.11+** | Programming language | https://python.org/downloads |
| **Git** | Version control | https://git-scm.com/downloads |
| **VS Code** | Code editor | https://code.visualstudio.com |
| **Docker Desktop** | Container runtime | https://docker.com/products/docker-desktop |
| **Postman** (optional) | API testing tool | https://postman.com/downloads |

### How to Check If They're Installed

Open a terminal (Command Prompt on Windows, Terminal on Mac/Linux) and type:

```bash
python --version    # Should show: Python 3.11.x or higher
git --version       # Should show: git version 2.x.x
docker --version    # Should show: Docker version 24.x.x
```

### Installing Python (If Not Installed)

**Windows:**
1. Go to https://python.org/downloads
2. Download Python 3.11+
3. **IMPORTANT:** Check "Add Python to PATH" during installation
4. Click "Install Now"
5. Verify: Open Command Prompt, type `python --version`

**Mac:**
```bash
brew install python@3.11
```

**Linux:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

---

## 2. Understanding the Basics

### What is an API?

Think of a **restaurant**:
- You (the client) look at the **menu** (API documentation)
- You tell the **waiter** (API endpoint) what you want
- The waiter goes to the **kitchen** (server/database)
- The waiter brings back your **food** (response/data)

You never go into the kitchen yourself. The API is the interface between you and the system.

### What is REST?

REST is a set of rules for how APIs should work:
- **GET** = Retrieve data (like reading a book from a shelf)
- **POST** = Create new data (like adding a new book to the shelf)
- **PUT** = Update existing data (like editing a book's title)
- **DELETE** = Remove data (like removing a book from the shelf)

### What is JSON?

JSON is a data format. It looks like this:
```json
{
    "name": "John",
    "age": 30,
    "hobbies": ["reading", "coding"]
}
```
It's how APIs send and receive data. Think of it as a standardized language that all computers understand.

### What is a Microservice?

Instead of one big application, you break it into small independent services:
- Each service does ONE job well
- Services talk to each other via APIs
- If one service breaks, others keep working
- You can update one service without touching others

---

## 3. Method 1: Run with Docker (Recommended)

Docker runs everything in isolated containers. You don't need to install PostgreSQL or configure AWS locally.

### Step 1: Navigate to the Project

```bash
cd cloud_library_microservices
```

### Step 2: Create Environment File

```bash
# Windows (Command Prompt)
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

### Step 3: Start All Services

```bash
docker-compose up -d
```

**What this does:**
- `-d` = Run in background (detached mode)
- Downloads required images (PostgreSQL, LocalStack)
- Builds our 4 services
- Starts everything in the correct order

**First time will take 3-5 minutes** (downloading images).

### Step 4: Verify Everything is Running

```bash
docker-compose ps
```

You should see all services as "Up":
```
NAME                    STATUS
cloud_library_db        Up (healthy)
cloud_library_auth      Up
cloud_library_data      Up
cloud_library_storage   Up
cloud_library_gateway   Up
cloud_library_localstack Up (healthy)
```

### Step 5: Open the API Documentation

Open your browser and go to:
- **Gateway (Main):** http://localhost:8000/docs
- **Auth Service:** http://localhost:8001/docs
- **Data Service:** http://localhost:8002/docs
- **Storage Service:** http://localhost:8003/docs

### Step 6: Stop Services

```bash
docker-compose down
```

To also delete the database data:
```bash
docker-compose down -v
```

---

## 4. Method 2: Run Locally (Without Docker)

If you prefer running services directly on your machine.

### Step 1: Install PostgreSQL

**Windows:** Download from https://www.postgresql.org/download/windows/

**Mac:**
```bash
brew install postgresql@16
brew services start postgresql@16
```

**Linux:**
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### Step 2: Create the Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database and user
CREATE DATABASE cloud_library;
CREATE USER admin WITH PASSWORD 'your_secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE cloud_library TO admin;
\q
```

### Step 3: Set Up Python Virtual Environment

```bash
# Navigate to project
cd cloud_library_microservices

# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Edit the `.env` file:
```bash
DATABASE_URL=postgresql://admin:your_secure_password_here@localhost:5432/cloud_library
JWT_SECRET_KEY=my-super-secret-key-for-development
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
AWS_REGION=us-east-1
```

### Step 5: Run Each Service (Separate Terminals)

Open 4 terminal windows and run one service in each:

**Terminal 1 - Auth Service:**
```bash
cd services/auth_service
uvicorn app.main:app --port 8001 --reload
```

**Terminal 2 - Data Service:**
```bash
cd services/data_service
uvicorn app.main:app --port 8002 --reload
```

**Terminal 3 - Storage Service:**
```bash
cd services/storage_service
uvicorn app.main:app --port 8003 --reload
```

**Terminal 4 - API Gateway:**
```bash
cd api_gateway
uvicorn app.main:app --port 8000 --reload
```

The `--reload` flag means the server restarts when you change code (great for development).

---

## 5. Testing the APIs

### Using Swagger UI (Browser)

1. Open http://localhost:8001/docs (Auth Service)
2. You'll see an interactive API documentation
3. Click on any endpoint to expand it
4. Click "Try it out"
5. Fill in the fields
6. Click "Execute"
7. See the response below

### Using curl (Terminal)

#### Test 1: Health Check
```bash
curl http://localhost:8000/health
```
Expected response:
```json
{"status": "healthy", "service": "API Gateway"}
```

#### Test 2: Register a New User
```bash
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "username": "john_doe",
    "password": "SecurePass123!",
    "full_name": "John Doe"
  }'
```

Expected response:
```json
{
  "access_token": "eyJhbGciOiJI...",
  "refresh_token": "eyJhbGciOiJI...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "john@example.com",
    "username": "john_doe",
    "role": "member",
    ...
  }
}
```

#### Test 3: Login
```bash
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

**Save the `access_token` from the response!** You'll need it for authenticated requests.

#### Test 4: Create a Book (Authenticated)
```bash
curl -X POST http://localhost:8002/books/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -d '{
    "title": "Clean Code",
    "author": "Robert C. Martin",
    "isbn": "9780132350884",
    "category": "Software Engineering",
    "published_year": 2008,
    "pages": 464,
    "rating": 4.5,
    "available_copies": 3
  }'
```

#### Test 5: Store JSON Document
```bash
curl -X POST http://localhost:8002/documents/ \
  -H "Content-Type: application/json" \
  -d '{
    "document_key": "user-prefs-001",
    "data": {
      "theme": "dark",
      "language": "en",
      "notifications": true,
      "favorites": ["Clean Code", "Design Patterns"]
    },
    "description": "User preferences",
    "category": "preferences"
  }'
```

#### Test 6: Retrieve JSON Document
```bash
curl http://localhost:8002/documents/key/user-prefs-001
```

#### Test 7: Store JSON in S3
```bash
curl -X POST http://localhost:8003/json/store \
  -H "Content-Type: application/json" \
  -d '{
    "key": "analytics/daily-2024-01-01",
    "data": {
      "total_users": 150,
      "active_today": 42,
      "books_borrowed": 18
    }
  }'
```

#### Test 8: Check All Service Health
```bash
curl http://localhost:8000/api/services/health
```

### Using Postman

1. Open Postman
2. Create a new Collection called "Cloud Library"
3. Add requests for each endpoint listed above
4. For authenticated requests:
   - Go to the "Authorization" tab
   - Select "Bearer Token"
   - Paste your access token

---

## 6. Understanding Each Component

### 6.1 How Authentication Works (Step by Step)

```
YOU                          AUTH SERVICE                    DATABASE
 │                               │                             │
 │ "I want to register"          │                             │
 │ email: john@example.com       │                             │
 │ password: MyPass123           │                             │
 ├──────────────────────────────►│                             │
 │                               │                             │
 │                               │ 1. Validate email format    │
 │                               │ 2. Check email not taken    │
 │                               ├────────────────────────────►│
 │                               │    "Email not in database"  │
 │                               │◄────────────────────────────┤
 │                               │                             │
 │                               │ 3. Hash password:           │
 │                               │    MyPass123 →              │
 │                               │    $2b$12$Lk9n...          │
 │                               │                             │
 │                               │ 4. Save user to database   │
 │                               ├────────────────────────────►│
 │                               │    "Saved! ID = 1"         │
 │                               │◄────────────────────────────┤
 │                               │                             │
 │                               │ 5. Create JWT token:        │
 │                               │    {user_id:1, role:member} │
 │                               │    + secret key             │
 │                               │    = eyJhbGci...            │
 │                               │                             │
 │ "Here's your token"           │                             │
 │ access_token: eyJhbGci...     │                             │
 │◄──────────────────────────────┤                             │
 │                               │                             │
 │ (Later) "Show me my books"    │                             │
 │ Header: Bearer eyJhbGci...    │                             │
 ├──────────────────────────────►│                             │
 │                               │ 6. Decode token             │
 │                               │ 7. Verify signature         │
 │                               │ 8. Check not expired        │
 │                               │ 9. Extract: user_id=1       │
 │                               │                             │
 │ "Token valid! user_id=1"      │                             │
 │◄──────────────────────────────┤                             │
```

### 6.2 How S3 Storage Works

```
YOU                     STORAGE SERVICE                    AWS S3
 │                            │                             │
 │ "Upload this PDF"          │                             │
 │ (file: report.pdf)         │                             │
 ├───────────────────────────►│                             │
 │                            │                             │
 │                            │ 1. Validate file size       │
 │                            │ 2. Generate unique key:     │
 │                            │    uploads/20240101_report.pdf
 │                            │ 3. PUT to S3               │
 │                            ├────────────────────────────►│
 │                            │    "Stored successfully"    │
 │                            │◄────────────────────────────┤
 │                            │                             │
 │ "Done! Here's the URL"     │                             │
 │ key: uploads/20240101...   │                             │
 │ url: https://s3.../...     │                             │
 │◄───────────────────────────┤                             │
 │                            │                             │
 │ "Download that file"       │                             │
 │ key: uploads/20240101...   │                             │
 ├───────────────────────────►│                             │
 │                            │ GET from S3                 │
 │                            ├────────────────────────────►│
 │                            │ (file bytes)                │
 │                            │◄────────────────────────────┤
 │ (file download starts)     │                             │
 │◄───────────────────────────┤                             │
```

### 6.3 How Lambda Processing Works

```
                              S3 BUCKET
                                 │
                                 │ File uploaded!
                                 │ (Event notification)
                                 ▼
                          ┌──────────────┐
                          │ AWS Lambda   │
                          │              │
                          │ 1. Wake up   │
                          │ 2. Read event│
                          │    (bucket,  │
                          │     key,     │
                          │     size)    │
                          │ 3. Download  │
                          │    file info │
                          │ 4. Extract   │
                          │    metadata  │
                          │ 5. Store     │
                          │    metadata  │
                          │    as JSON   │
                          │ 6. Shut down │
                          └──────┬───────┘
                                 │
                                 ▼
                          JSON BUCKET
                          (metadata stored)
```

---

## 7. AWS Setup (For Cloud Deployment)

### Prerequisites for AWS

1. **AWS Account:** Sign up at https://aws.amazon.com
2. **AWS CLI:** Install from https://aws.amazon.com/cli/
3. **IAM User:** Create a user with programmatic access

### Step 1: Configure AWS CLI

```bash
aws configure
```
Enter:
- Access Key ID: (from IAM user)
- Secret Access Key: (from IAM user)
- Default region: us-east-1
- Output format: json

### Step 2: Create S3 Buckets

```bash
# Create file storage bucket
aws s3 mb s3://cloud-library-storage --region us-east-1

# Create JSON data bucket
aws s3 mb s3://cloud-library-json-data --region us-east-1
```

### Step 3: Deploy Lambda Functions

Using AWS SAM (Serverless Application Model):

```bash
# Install SAM CLI
pip install aws-sam-cli

# Deploy File Processor
cd aws_lambda/file_processor
sam build
sam deploy --guided

# Deploy Data Transformer
cd ../data_transformer
sam build
sam deploy --guided
```

### Step 4: Deploy with Terraform (Alternative)

```bash
cd infrastructure/terraform

# Initialize Terraform
terraform init

# Preview what will be created
terraform plan

# Create the infrastructure
terraform apply
```

### Step 5: Update Environment Variables

Update your `.env` file with real AWS values:
```
AWS_ACCESS_KEY_ID=AKIA...your_real_key
AWS_SECRET_ACCESS_KEY=your_real_secret
AWS_REGION=us-east-1
S3_BUCKET_NAME=cloud-library-storage
S3_JSON_BUCKET_NAME=cloud-library-json-data
```

---

## 8. Troubleshooting Common Issues

### Problem: "Port already in use"

**Error:** `Address already in use: port 8001`

**Fix:**
```bash
# Find what's using the port (Windows)
netstat -ano | findstr :8001

# Find what's using the port (Mac/Linux)
lsof -i :8001

# Kill the process
# Windows: taskkill /PID <PID_NUMBER> /F
# Mac/Linux: kill -9 <PID_NUMBER>
```

### Problem: "Database connection refused"

**Error:** `could not connect to server: Connection refused`

**Fix:**
1. Make sure PostgreSQL is running:
   ```bash
   # Windows: Check Services app
   # Mac:
   brew services list
   # Linux:
   sudo systemctl status postgresql
   ```
2. Verify DATABASE_URL in `.env` is correct
3. Make sure the database exists:
   ```bash
   psql -U postgres -l  # List all databases
   ```

### Problem: "Module not found"

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Fix:**
```bash
# Make sure virtual environment is activated
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: "Docker build fails"

**Fix:**
```bash
# Remove old containers and rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

### Problem: "AWS credentials not configured"

**Error:** `NoCredentialsError`

**Fix for local development:**
Use LocalStack (fake AWS) by setting:
```
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
```
And endpoint:
```
AWS_ENDPOINT_URL=http://localhost:4566
```

### Problem: "JWT token expired"

**Error:** `401: Invalid or expired token`

**Fix:** Get a new token by logging in again, or use the refresh endpoint:
```bash
curl -X POST http://localhost:8001/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "your_refresh_token_here"}'
```

---

## 9. Next Steps & Learning Path

### Immediate Next Steps

1. ✅ Get the project running (Docker or locally)
2. ✅ Test all endpoints using Swagger UI
3. ✅ Read the ARCHITECTURE.md file
4. ✅ Try modifying a route and see the change
5. ✅ Add a new field to the Book model

### Learning Path (In Order)

```
Week 1: Python Basics
  └── Variables, functions, classes, modules

Week 2: FastAPI Basics
  ├── Routes, request/response
  ├── Query parameters, path parameters
  └── Dependency injection

Week 3: Databases
  ├── SQL basics (SELECT, INSERT, UPDATE, DELETE)
  ├── SQLAlchemy ORM
  └── PostgreSQL setup

Week 4: Authentication
  ├── Password hashing (why bcrypt?)
  ├── JWT tokens (how they work)
  └── Role-based access control

Week 5: AWS Fundamentals
  ├── S3 (object storage)
  ├── Lambda (serverless)
  ├── IAM (permissions)
  └── boto3 (Python SDK)

Week 6: Architecture
  ├── Microservices patterns
  ├── API Gateway pattern
  ├── Docker & containers
  └── Docker Compose
```

### Recommended Resources

| Topic | Resource |
|-------|----------|
| FastAPI | https://fastapi.tiangolo.com/tutorial/ |
| SQLAlchemy | https://docs.sqlalchemy.org/en/20/tutorial/ |
| JWT | https://jwt.io/introduction |
| AWS S3 | https://docs.aws.amazon.com/s3/ |
| AWS Lambda | https://docs.aws.amazon.com/lambda/ |
| Docker | https://docs.docker.com/get-started/ |
| Microservices | "Building Microservices" by Sam Newman |

### Practice Challenges

1. **Easy:** Add a "search by ISBN" endpoint to the Data Service
2. **Medium:** Add email verification during registration
3. **Hard:** Add rate limiting to the API Gateway
4. **Expert:** Add a notification service that emails users when books are available

---

## Summary of What You've Learned

By completing this setup, you now understand:

- ✅ **Microservice Architecture** - Breaking apps into independent services
- ✅ **FastAPI** - Building REST APIs in Python
- ✅ **SQLAlchemy** - Interacting with databases using Python
- ✅ **PostgreSQL** - Relational database with JSON support
- ✅ **JWT Authentication** - Stateless token-based security
- ✅ **IAM Roles** - Permission-based access control
- ✅ **AWS S3** - Cloud file storage
- ✅ **AWS Lambda** - Serverless computing
- ✅ **Docker** - Containerization
- ✅ **API Gateway Pattern** - Centralized routing

Congratulations! This covers many real-world concepts used in production systems at companies like Netflix, Amazon, and Uber. 🎉
