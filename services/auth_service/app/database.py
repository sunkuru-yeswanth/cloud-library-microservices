"""
Auth Service Database Connection
=================================
Sets up SQLAlchemy engine, session, and base class.

BEGINNER EXPLANATION:
- Engine = The connection to the database (like a phone line)
- SessionLocal = A factory that creates individual sessions (conversations)
- Base = Parent class for all database models (tables)
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings


# Create the database engine (connection pool)
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
# ┌─────────────────────────────────────────────────────────────────────┐
# │ POSTGRESQL SWITCH: The connect_args line above can be simplified to:│
# │                                                                     │
# │ connect_args = {}                                                   │
# │                                                                     │
# │ "check_same_thread" is SQLite-only. PostgreSQL doesn't need it.     │
# │ For PostgreSQL, you may optionally add pool settings:               │
# │                                                                     │
# │ engine = create_engine(                                             │
# │     settings.DATABASE_URL,                                          │
# │     echo=settings.DEBUG,                                            │
# │     pool_size=5,            # Number of persistent connections      │
# │     max_overflow=10,        # Extra connections when pool is full   │
# │     pool_pre_ping=True,     # Test connections before using them    │
# │ )                                                                   │
# └─────────────────────────────────────────────────────────────────────┘
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.DEBUG,  # Print SQL queries in debug mode
)

# Create a session factory
SessionLocal = sessionmaker(
    autocommit=False,  # Don't auto-commit (we control when to save)
    autoflush=False,   # Don't auto-flush (we control when to sync)
    bind=engine,       # Connect sessions to our engine
)

# Base class for all models
Base = declarative_base()


def get_db():
    """
    Dependency that provides a database session.
    
    Usage in route:
        @router.get("/users")
        def get_users(db: Session = Depends(get_db)):
            ...
    
    The 'yield' ensures the session is closed after the request,
    even if an error occurs (like a try/finally block).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
