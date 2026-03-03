"""
Unit tests for the database module — connection management, initialization, and schema.
These tests run against the COMPLETE database module (no stubs).
"""

import os
import sqlite3

import pytest

from src.database import dict_factory, get_db, init_db


@pytest.fixture(autouse=True)
def isolate_db(tmp_path):
    """Use a fresh temp database for each test."""
    test_db = str(tmp_path / "test.db")
    os.environ["DATABASE_URL"] = test_db
    import src.database
    src.database.DATABASE_URL = test_db
    src.database.init_db()
    yield test_db


class TestDictFactory:
    def test_converts_row_to_dict(self, isolate_db):
        conn = sqlite3.connect(isolate_db)
        conn.row_factory = dict_factory
        conn.execute(
            """INSERT INTO service_requests
               (title, description, category, citizen_name, citizen_email, address)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ("Test", "Test description", "roads", "User", "u@example.com", "123 St"),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM service_requests WHERE id = 1").fetchone()
        conn.close()
        assert isinstance(row, dict)
        assert row["title"] == "Test"
        assert "id" in row

    def test_all_columns_present(self, isolate_db):
        conn = sqlite3.connect(isolate_db)
        conn.row_factory = dict_factory
        conn.execute(
            """INSERT INTO service_requests
               (title, description, category, citizen_name, citizen_email, address)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ("T", "D", "other", "N", "e@e.com", "A"),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM service_requests WHERE id = 1").fetchone()
        conn.close()
        expected_cols = {
            "id", "title", "description", "category", "status", "priority",
            "citizen_name", "citizen_email", "address", "phone",
            "created_at", "updated_at", "resolved_at", "assigned_to", "notes",
        }
        assert set(row.keys()) == expected_cols


class TestGetDb:
    def test_context_manager_yields_connection(self):
        with get_db() as conn:
            assert conn is not None

    def test_auto_commit_on_success(self):
        with get_db() as conn:
            conn.execute(
                """INSERT INTO service_requests
                   (title, description, category, citizen_name, citizen_email, address)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                ("Commit Test", "Description here", "parks", "User", "u@e.com", "Addr"),
            )
        with get_db() as conn:
            row = conn.execute("SELECT * FROM service_requests WHERE title = ?", ("Commit Test",)).fetchone()
            assert row is not None

    def test_rollback_on_error(self):
        try:
            with get_db() as conn:
                conn.execute(
                    """INSERT INTO service_requests
                       (title, description, category, citizen_name, citizen_email, address)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    ("Rollback Test", "Description", "parks", "User", "u@e.com", "Addr"),
                )
                raise RuntimeError("Intentional error")
        except RuntimeError:
            pass
        with get_db() as conn:
            row = conn.execute("SELECT * FROM service_requests WHERE title = ?", ("Rollback Test",)).fetchone()
            assert row is None

    def test_row_factory_returns_dicts(self):
        with get_db() as conn:
            conn.execute(
                """INSERT INTO service_requests
                   (title, description, category, citizen_name, citizen_email, address)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                ("Dict Test", "Description text", "roads", "User", "u@e.com", "Addr"),
            )
        with get_db() as conn:
            row = conn.execute("SELECT * FROM service_requests LIMIT 1").fetchone()
            assert isinstance(row, dict)


class TestInitDb:
    def test_creates_service_requests_table(self, isolate_db):
        with get_db() as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='service_requests'"
            ).fetchall()
            assert len(tables) == 1

    def test_creates_indexes(self, isolate_db):
        with get_db() as conn:
            indexes = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'"
            ).fetchall()
            index_names = {idx["name"] for idx in indexes}
            assert "idx_status" in index_names
            assert "idx_category" in index_names
            assert "idx_created_at" in index_names

    def test_table_has_correct_columns(self, isolate_db):
        with get_db() as conn:
            cursor = conn.execute("PRAGMA table_info(service_requests)")
            columns = {row["name"] for row in cursor.fetchall()}
            expected = {
                "id", "title", "description", "category", "status", "priority",
                "citizen_name", "citizen_email", "address", "phone",
                "created_at", "updated_at", "resolved_at", "assigned_to", "notes",
            }
            assert columns == expected

    def test_default_values(self, isolate_db):
        with get_db() as conn:
            conn.execute(
                """INSERT INTO service_requests
                   (title, description, citizen_name, citizen_email, address)
                   VALUES (?, ?, ?, ?, ?)""",
                ("Defaults Test", "Check defaults", "User", "u@e.com", "123 St"),
            )
        with get_db() as conn:
            row = conn.execute("SELECT * FROM service_requests WHERE id = 1").fetchone()
            assert row["status"] == "pending"
            assert row["priority"] == "medium"
            assert row["category"] == "other"
            assert row["created_at"] is not None

    def test_idempotent_init(self, isolate_db):
        """init_db can be called multiple times without error."""
        init_db()
        init_db()
        with get_db() as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='service_requests'"
            ).fetchall()
            assert len(tables) == 1
