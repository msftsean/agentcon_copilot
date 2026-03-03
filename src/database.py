"""
Database setup and connection management for SQLite.

This module handles database initialization, table creation,
and provides a context manager for database connections.
"""

import os
import sqlite3
from contextlib import contextmanager

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "service_requests.db")


def dict_factory(cursor: sqlite3.Cursor, row: tuple) -> dict:
    """Convert SQLite rows to dictionaries."""
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))


@contextmanager
def get_db():
    """
    Context manager for database connections.

    Yields a connection with row_factory set to return dictionaries.
    Automatically commits on success and rolls back on error.

    Usage:
        with get_db() as conn:
            cursor = conn.execute("SELECT * FROM service_requests")
            rows = cursor.fetchall()
    """
    conn = sqlite3.connect(DATABASE_URL)
    conn.row_factory = dict_factory
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """
    Initialize the database with required tables and indexes.

    Creates the service_requests table if it doesn't exist,
    along with indexes for common query patterns.
    """
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS service_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'other',
                status TEXT NOT NULL DEFAULT 'pending',
                priority TEXT NOT NULL DEFAULT 'medium',
                citizen_name TEXT NOT NULL,
                citizen_email TEXT NOT NULL,
                address TEXT NOT NULL,
                phone TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT,
                resolved_at TEXT,
                assigned_to TEXT,
                notes TEXT
            )
        """)

        # Create indexes for common query patterns
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_status ON service_requests(status)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_category ON service_requests(category)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_created_at ON service_requests(created_at)
        """)


# Auto-initialize database on import
init_db()
