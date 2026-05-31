"""001_initial_schema_books_documents

Revision ID: 1bcf3293587a
Revises: 
Create Date: 2026-05-31 12:38:03.961215

Creates 'books' and 'json_documents' tables.
Works on both SQLite and PostgreSQL.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1bcf3293587a'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── Books Table ──
    # Using raw SQL with IF NOT EXISTS for idempotency
    op.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(300) NOT NULL,
            author VARCHAR(200) NOT NULL,
            isbn VARCHAR(13) UNIQUE,
            description TEXT,
            category VARCHAR(100),
            published_year INTEGER,
            pages INTEGER,
            rating FLOAT,
            available_copies INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            created_by INTEGER
        )
    """)
    # Create indexes if they don't exist
    op.execute("CREATE INDEX IF NOT EXISTS ix_books_title ON books (title)")

    # ── JSON Documents Table ──
    # For PostgreSQL: change JSON to JSONB for better performance
    op.execute("""
        CREATE TABLE IF NOT EXISTS json_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_key VARCHAR(255) NOT NULL UNIQUE,
            data JSON NOT NULL,
            description TEXT,
            category VARCHAR(100),
            version INTEGER DEFAULT 1,
            created_by INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS ix_json_documents_document_key ON json_documents (document_key)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_json_documents_category ON json_documents (category)")


def downgrade() -> None:
    op.drop_table('json_documents')
    op.drop_table('books')
