"""002_seed_books_and_documents

Revision ID: 781c3a0eca1b
Revises: 1bcf3293587a
Create Date: 2026-05-31 12:38:38.483028

Seed Data Migration
====================
Inserts initial books and documents into ALL environments.
Runs on `alembic upgrade head` — any fresh database gets this catalog.

Environment behavior:
  - ALL envs: Core book catalog (15 books)
  - dev/staging: Extra sample documents for testing
  - prod: Only the book catalog (no test documents)
"""
from typing import Sequence, Union
import os
import json
from datetime import datetime

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '781c3a0eca1b'
down_revision: Union[str, None] = '1bcf3293587a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# ┌─────────────────────────────────────────────────────────────────────────┐
# │ ENVIRONMENT DETECTION:                                                   │
# │ Set APP_ENV=dev|staging|prod in .env or system environment.             │
# └─────────────────────────────────────────────────────────────────────────┘
ENV = os.environ.get("APP_ENV", "dev")

# Table references for bulk_insert (no ORM dependency)
books_table = sa.table(
    'books',
    sa.column('title', sa.String),
    sa.column('author', sa.String),
    sa.column('isbn', sa.String),
    sa.column('description', sa.Text),
    sa.column('category', sa.String),
    sa.column('published_year', sa.Integer),
    sa.column('pages', sa.Integer),
    sa.column('available_copies', sa.Integer),
    sa.column('created_at', sa.DateTime),
    sa.column('updated_at', sa.DateTime),
)

documents_table = sa.table(
    'json_documents',
    sa.column('document_key', sa.String),
    sa.column('data', sa.JSON),
    sa.column('description', sa.Text),
    sa.column('category', sa.String),
    sa.column('version', sa.Integer),
    sa.column('created_at', sa.DateTime),
    sa.column('updated_at', sa.DateTime),
)


def upgrade() -> None:
    """Seed books and documents based on environment. Idempotent — skips existing records."""
    now = datetime.utcnow()
    conn = op.get_bind()

    # ══════════════════════════════════════════════════════════════════════
    # BOOKS — Inserted in ALL environments (dev, staging, prod)
    # ══════════════════════════════════════════════════════════════════════
    books = [
        {'title': 'Clean Code', 'author': 'Robert Martin', 'isbn': '9780132350884', 'published_year': 2008, 'category': 'Programming', 'description': 'A handbook of agile software craftsmanship', 'pages': 464, 'available_copies': 3},
        {'title': 'The Pragmatic Programmer', 'author': 'Andrew Hunt', 'isbn': '9780135957059', 'published_year': 2019, 'category': 'Programming', 'description': 'Your journey to mastery, 20th anniversary edition', 'pages': 352, 'available_copies': 2},
        {'title': 'Design Patterns', 'author': 'Gang of Four', 'isbn': '9780201633610', 'published_year': 1994, 'category': 'Software Engineering', 'description': 'Elements of reusable object-oriented software', 'pages': 395, 'available_copies': 2},
        {'title': 'Introduction to Algorithms', 'author': 'Thomas Cormen', 'isbn': '9780262033848', 'published_year': 2009, 'category': 'Computer Science', 'description': 'Comprehensive algorithms textbook (CLRS)', 'pages': 1312, 'available_copies': 4},
        {'title': 'Python Crash Course', 'author': 'Eric Matthes', 'isbn': '9781593279288', 'published_year': 2019, 'category': 'Programming', 'description': 'A hands-on, project-based introduction to programming', 'pages': 544, 'available_copies': 5},
        {'title': 'The Art of Computer Programming', 'author': 'Donald Knuth', 'isbn': '9780201896831', 'published_year': 1997, 'category': 'Computer Science', 'description': 'The bible of fundamental algorithms', 'pages': 672, 'available_copies': 1},
        {'title': 'Refactoring', 'author': 'Martin Fowler', 'isbn': '9780134757599', 'published_year': 2018, 'category': 'Software Engineering', 'description': 'Improving the design of existing code', 'pages': 448, 'available_copies': 3},
        {'title': 'Head First Design Patterns', 'author': 'Eric Freeman', 'isbn': '9780596007126', 'published_year': 2004, 'category': 'Programming', 'description': 'Building extensible and maintainable OO software', 'pages': 694, 'available_copies': 2},
        {'title': 'Structure and Interpretation of Computer Programs', 'author': 'Harold Abelson', 'isbn': '9780262510875', 'published_year': 1996, 'category': 'Computer Science', 'description': 'Classic MIT computer science textbook', 'pages': 657, 'available_copies': 2},
        {'title': 'Code Complete', 'author': 'Steve McConnell', 'isbn': '9780735619678', 'published_year': 2004, 'category': 'Software Engineering', 'description': 'A practical handbook of software construction', 'pages': 960, 'available_copies': 3},
        {'title': 'You Dont Know JS', 'author': 'Kyle Simpson', 'isbn': '9781491950296', 'published_year': 2015, 'category': 'Programming', 'description': 'Deep dive into JavaScript core mechanisms', 'pages': 278, 'available_copies': 4},
        {'title': 'Eloquent JavaScript', 'author': 'Marijn Haverbeke', 'isbn': '9781593279509', 'published_year': 2018, 'category': 'Programming', 'description': 'A modern introduction to programming', 'pages': 472, 'available_copies': 3},
        {'title': 'Cracking the Coding Interview', 'author': 'Gayle McDowell', 'isbn': '9780984782857', 'published_year': 2015, 'category': 'Interview Prep', 'description': '189 programming questions and solutions', 'pages': 687, 'available_copies': 5},
        {'title': 'Operating System Concepts', 'author': 'Abraham Silberschatz', 'isbn': '9781118063330', 'published_year': 2012, 'category': 'Computer Science', 'description': 'Fundamental OS concepts (Dinosaur Book)', 'pages': 976, 'available_copies': 2},
        {'title': 'Computer Networking', 'author': 'James Kurose', 'isbn': '9780133594140', 'published_year': 2016, 'category': 'Networking', 'description': 'A top-down approach to networking', 'pages': 864, 'available_copies': 3},
    ]

    # Insert books (idempotent: skip if ISBN already exists)
    inserted = 0
    for book in books:
        exists = conn.execute(
            sa.text("SELECT 1 FROM books WHERE isbn = :isbn"),
            {'isbn': book['isbn']}
        ).fetchone()
        if not exists:
            book['created_at'] = now
            book['updated_at'] = now
            conn.execute(books_table.insert().values(**book))
            inserted += 1
    print(f"  [SEED] Books: {inserted} inserted, {len(books) - inserted} already existed")

    # ══════════════════════════════════════════════════════════════════════
    # DOCUMENTS — Sample documents (dev/staging get more, prod gets basics)
    # ══════════════════════════════════════════════════════════════════════
    documents = [
        {
            'document_key': 'config/library-settings',
            'data': json.dumps({'library_name': 'Cloud City Library', 'max_borrow_days': 14, 'max_books_per_user': 5, 'late_fee_per_day': 0.50, 'opening_hours': '9:00 AM - 9:00 PM'}),
            'description': 'Global library configuration',
            'category': 'config',
            'version': 1,
            'created_at': now,
            'updated_at': now,
        },
        {
            'document_key': 'policies/general-2026',
            'data': json.dumps({'title': 'Library Policies 2026', 'rules': ['Return books within 14 days', 'Late fee: $0.50/day', 'Max 5 books per member', 'Digital resources unlimited']}),
            'description': 'General library policies',
            'category': 'policy',
            'version': 1,
            'created_at': now,
            'updated_at': now,
        },
    ]

    # Extra test documents for dev/staging only
    if ENV in ('dev', 'staging', 'development', 'test'):
        documents.extend([
            {
                'document_key': 'newsletters/may-2026',
                'data': json.dumps({'title': 'New Acquisitions - May 2026', 'new_books': 15, 'highlights': ['The Pragmatic Programmer', 'Design Patterns', 'Python Crash Course']}),
                'description': 'Monthly newsletter',
                'category': 'newsletter',
                'version': 1,
                'created_at': now,
                'updated_at': now,
            },
            {
                'document_key': 'reports/annual-2025',
                'data': json.dumps({'title': 'Annual Report 2025', 'total_members': 1250, 'books_borrowed': 15430, 'popular_category': 'Programming', 'growth': '22%'}),
                'description': 'Yearly summary statistics',
                'category': 'report',
                'version': 1,
                'created_at': now,
                'updated_at': now,
            },
            {
                'document_key': 'guides/python-path',
                'data': json.dumps({'title': 'Python Programming Guide', 'path': [{'step': 1, 'book': 'Python Crash Course', 'weeks': 4}, {'step': 2, 'book': 'Eloquent JavaScript', 'weeks': 3}, {'step': 3, 'book': 'Design Patterns', 'weeks': 6}]}),
                'description': 'Recommended reading path for Python developers',
                'category': 'guide',
                'version': 1,
                'created_at': now,
                'updated_at': now,
            },
            {
                'document_key': 'events/summer-reading-2026',
                'data': json.dumps({'event_name': 'Summer Reading Challenge', 'start_date': '2026-06-01', 'end_date': '2026-08-31', 'goal_books': 10, 'prizes': ['Gift Card', 'Free Membership', 'Book Bundle']}),
                'description': 'Summer reading challenge event details',
                'category': 'event',
                'version': 1,
                'created_at': now,
                'updated_at': now,
            },
        ])

    # Insert documents (idempotent: skip if document_key already exists)
    inserted = 0
    for doc in documents:
        exists = conn.execute(
            sa.text("SELECT 1 FROM json_documents WHERE document_key = :key"),
            {'key': doc['document_key']}
        ).fetchone()
        if not exists:
            conn.execute(documents_table.insert().values(**doc))
            inserted += 1
    print(f"  [SEED] Documents: {inserted} inserted, {len(documents) - inserted} already existed")


def downgrade() -> None:
    """Remove all seeded data."""
    op.execute("DELETE FROM books WHERE isbn IN ('9780132350884','9780135957059','9780201633610','9780262033848','9781593279288','9780201896831','9780134757599','9780596007126','9780262510875','9780735619678','9781491950296','9781593279509','9780984782857','9781118063330','9780133594140')")
    op.execute("DELETE FROM json_documents WHERE document_key IN ('config/library-settings','policies/general-2026','newsletters/may-2026','reports/annual-2025','guides/python-path','events/summer-reading-2026')")
