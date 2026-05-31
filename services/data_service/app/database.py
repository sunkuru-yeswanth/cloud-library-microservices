"""
Data Service Database Connection
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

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
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args, echo=settings.DEBUG)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency: Provide a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
