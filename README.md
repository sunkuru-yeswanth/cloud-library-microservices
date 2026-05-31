# Cloud Library Microservices

## A Complete Python Microservices Project

**Technologies:** FastAPI • SQLAlchemy • PostgreSQL • AWS Lambda • S3 • JWT • IAM Roles

---

## What This Project Does

This is a **Cloud Library Management System** built using **microservice architecture**. Instead of one big application, it's split into 4 independent services that communicate with each other:

| Service | Port | Responsibility |
|---------|------|----------------|
| **API Gateway** | 8000 | Single entry point, routes requests to correct service |
| **Auth Service** | 8001 | User registration, login, JWT tokens, IAM roles |
| **Data Service** | 8002 | Book catalog, JSON document storage (PostgreSQL) |
| **Storage Service** | 8003 | File upload/download (S3), JSON storage in S3 |

Plus **2 AWS Lambda functions** for serverless file processing.

---

## Quick Start

```bash
# 1. Clone and enter the project
cd cloud_library_microservices

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment variables
cp .env.example .env

# 4. Start with Docker (easiest way)
docker-compose up -d

# 5. Open the API documentation
# Gateway:  http://localhost:8000/docs
# Auth:     http://localhost:8001/docs
# Data:     http://localhost:8002/docs
# Storage:  http://localhost:8003/docs
```

---

## Project Structure

```
cloud_library_microservices/
│
├── api_gateway/                 # 🚪 Single entry point for all clients
│   ├── app/
│   │   ├── main.py             # FastAPI app
│   │   ├── config.py           # Configuration
│   │   └── proxy.py            # Request forwarding logic
│   ├── Dockerfile
│   └── requirements.txt
│
├── services/
│   ├── auth_service/            # 🔐 Authentication & Authorization
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── dependencies.py
│   │   │   ├── models/         # Database tables
│   │   │   ├── schemas/        # Request/Response validation
│   │   │   ├── crud/           # Database operations
│   │   │   ├── routes/         # API endpoints
│   │   │   └── security/       # JWT, passwords, IAM
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── data_service/            # 📚 PostgreSQL Data Management
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models/         # Book, JsonDocument tables
│   │   │   ├── schemas/        # Validation schemas
│   │   │   ├── crud/           # CRUD operations
│   │   │   └── routes/         # API endpoints
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   └── storage_service/         # ☁️ AWS S3 File Operations
│       ├── app/
│       │   ├── main.py
│       │   ├── s3_client.py    # S3 operations wrapper
│       │   ├── schemas/        # File schemas
│       │   └── routes/         # Upload, download, JSON storage
│       ├── Dockerfile
│       └── requirements.txt
│
├── aws_lambda/                  # ⚡ Serverless Functions
│   ├── file_processor/          # Processes uploaded files
│   │   ├── handler.py
│   │   └── template.yaml       # SAM deployment template
│   └── data_transformer/        # Converts data formats
│       ├── handler.py
│       └── template.yaml
│
├── shared/                      # 🔧 Shared utilities
│   ├── middleware/
│   │   └── auth_middleware.py
│   └── utils/
│       └── response.py
│
├── infrastructure/              # 🏗️ Deployment configuration
│   └── terraform/
│       └── main.tf             # AWS infrastructure as code
│
├── docker-compose.yml           # 🐳 Run everything locally
├── requirements.txt             # All dependencies
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── ARCHITECTURE.md              # Deep-dive architecture explanation
└── SETUP_GUIDE.md               # Step-by-step beginner guide
```

---

## API Endpoints Overview

### Auth Service (`/api/auth/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create new user account |
| POST | `/api/auth/login` | Login and get JWT token |
| GET | `/api/auth/verify` | Verify a JWT token |
| POST | `/api/auth/refresh` | Refresh expired access token |
| GET | `/api/auth/me` | Get current user profile |
| PUT | `/api/auth/roles/update` | Change user role (admin only) |
| GET | `/api/auth/roles/permissions/{role}` | View role permissions |

### Data Service (`/api/data/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/data/books/` | Add a new book |
| GET | `/api/data/books/` | List all books (with search/filter) |
| GET | `/api/data/books/{id}` | Get book details |
| PUT | `/api/data/books/{id}` | Update a book |
| DELETE | `/api/data/books/{id}` | Delete a book |
| POST | `/api/data/documents/` | Store JSON document |
| GET | `/api/data/documents/` | List JSON documents |
| GET | `/api/data/documents/key/{key}` | Get JSON by key |
| PUT | `/api/data/documents/key/{key}` | Update JSON document |
| DELETE | `/api/data/documents/key/{key}` | Delete JSON document |

### Storage Service (`/api/storage/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/storage/files/upload` | Upload file to S3 |
| GET | `/api/storage/files/download/{key}` | Download file from S3 |
| GET | `/api/storage/files/list` | List files in S3 |
| GET | `/api/storage/files/presigned-url/{key}` | Get temporary download URL |
| DELETE | `/api/storage/files/{key}` | Delete file from S3 |
| POST | `/api/storage/json/store` | Store JSON in S3 |
| GET | `/api/storage/json/retrieve/{key}` | Retrieve JSON from S3 |
| GET | `/api/storage/json/list` | List JSON documents in S3 |
| DELETE | `/api/storage/json/{key}` | Delete JSON from S3 |

---

## Key Concepts Covered

1. **FastAPI** - Modern Python web framework with auto-docs
2. **SQLAlchemy** - ORM for PostgreSQL database operations
3. **PostgreSQL** - Relational database with JSON support
4. **Microservice Architecture** - Independent, scalable services
5. **JWT Authentication** - Stateless token-based auth
6. **IAM Roles** - Role-based access control (Admin, Librarian, Member, Viewer)
7. **AWS S3** - Cloud file storage
8. **AWS Lambda** - Serverless computing
9. **Docker** - Containerization for easy deployment
10. **API Gateway Pattern** - Single entry point for microservices

---

## Documentation Files

- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete step-by-step setup instructions
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Deep-dive into the architecture

---

## License

This project is for educational purposes.
