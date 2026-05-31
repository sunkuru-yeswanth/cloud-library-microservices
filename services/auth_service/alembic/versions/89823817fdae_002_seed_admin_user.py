"""002_seed_admin_user

Revision ID: 89823817fdae
Revises: cc2f8de28547
Create Date: 2026-05-31 12:38:26.599768

Seed Data Migration
====================
This migration inserts default users into ALL environments (dev, staging, prod).
It runs as part of `alembic upgrade head` — so any new database gets this data.

To add environment-specific behavior, check the ENV variable (see below).
"""
from typing import Sequence, Union
import os
from datetime import datetime

from alembic import op
import sqlalchemy as sa
import bcrypt


# revision identifiers, used by Alembic.
revision: str = '89823817fdae'
down_revision: Union[str, None] = 'cc2f8de28547'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# ┌─────────────────────────────────────────────────────────────────────────┐
# │ ENVIRONMENT DETECTION:                                                   │
# │ Set APP_ENV=dev|staging|prod in your .env or system environment.        │
# │ This controls what seed data gets inserted.                              │
# │                                                                          │
# │ - dev/staging: Gets admin + test users                                  │
# │ - prod: Gets only the admin user (no test accounts)                     │
# └─────────────────────────────────────────────────────────────────────────┘
ENV = os.environ.get("APP_ENV", "dev")


def _hash_password(password: str) -> str:
    """Hash a password using bcrypt (same logic as app/security/password.py)."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


# Users table reference for bulk_insert
users_table = sa.table(
    'users',
    sa.column('email', sa.String),
    sa.column('username', sa.String),
    sa.column('hashed_password', sa.String),
    sa.column('full_name', sa.String),
    sa.column('role', sa.String),
    sa.column('is_active', sa.Boolean),
    sa.column('created_at', sa.DateTime),
)


def upgrade() -> None:
    """Seed default users based on environment. Idempotent — skips existing users."""
    now = datetime.utcnow()
    conn = op.get_bind()

    # ── Admin user (ALL environments) ──
    seed_users = [
        {
            'email': 'admin@library.com',
            'username': 'admin',
            'hashed_password': _hash_password('password123'),
            'full_name': 'Admin User',
            'role': 'admin',
            'is_active': True,
            'created_at': now,
        },
    ]

    # ── Test users (dev and staging ONLY — NOT production) ──
    if ENV in ('dev', 'staging', 'development', 'test'):
        seed_users.extend([
            {
                'email': 'librarian@library.com',
                'username': 'librarian',
                'hashed_password': _hash_password('password123'),
                'full_name': 'Jane Librarian',
                'role': 'librarian',
                'is_active': True,
                'created_at': now,
            },
            {
                'email': 'member@library.com',
                'username': 'member',
                'hashed_password': _hash_password('password123'),
                'full_name': 'John Member',
                'role': 'member',
                'is_active': True,
                'created_at': now,
            },
        ])

    # Insert only if user doesn't already exist (idempotent)
    for user in seed_users:
        exists = conn.execute(
            sa.text("SELECT 1 FROM users WHERE email = :email"),
            {'email': user['email']}
        ).fetchone()
        if not exists:
            conn.execute(users_table.insert().values(**user))
            print(f"  [SEED] Created user: {user['email']}")
        else:
            print(f"  [SEED] Skipped (exists): {user['email']}")


def downgrade() -> None:
    """Remove seeded users."""
    op.execute("DELETE FROM users WHERE email IN ('admin@library.com', 'librarian@library.com', 'member@library.com')")
