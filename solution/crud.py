"""
CRUD operations for the City Service Request Tracker.
SOLUTION FILE — Complete implementation with all functions working.
"""

from datetime import datetime
from typing import Optional

from src.database import get_db
from src.models import ServiceRequestCreate, StatusUpdate


def create_request(request: ServiceRequestCreate) -> dict:
    """Create a new service request in the database."""
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO service_requests
                (title, description, category, priority, citizen_name,
                 citizen_email, address, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request.title,
                request.description,
                request.category.value,
                request.priority.value,
                request.citizen_name,
                request.citizen_email,
                request.address,
                request.phone,
            ),
        )
        request_id = cursor.lastrowid
        return conn.execute(
            "SELECT * FROM service_requests WHERE id = ?", (request_id,)
        ).fetchone()


def get_request_by_id(request_id: int) -> Optional[dict]:
    """Retrieve a single service request by its ID."""
    with get_db() as conn:
        return conn.execute(
            "SELECT * FROM service_requests WHERE id = ?", (request_id,)
        ).fetchone()


def get_all_requests(
    status: Optional[str] = None,
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> list[dict]:
    """Retrieve all service requests with optional filtering and pagination."""
    with get_db() as conn:
        query = "SELECT * FROM service_requests"
        conditions = []
        params = []

        if status:
            conditions.append("status = ?")
            params.append(status)
        if category:
            conditions.append("category = ?")
            params.append(category)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, skip])

        return conn.execute(query, params).fetchall()


def update_request_status(request_id: int, status_update: StatusUpdate) -> Optional[dict]:
    """Update the status of a service request (BUG-FREE version)."""
    with get_db() as conn:
        existing = conn.execute(
            "SELECT * FROM service_requests WHERE id = ?", (request_id,)
        ).fetchone()

        if not existing:
            return None

        now = datetime.now().isoformat()

        # Update status AND updated_at timestamp (this is the fix!)
        conn.execute(
            "UPDATE service_requests SET status = ?, updated_at = ? WHERE id = ?",
            (status_update.status.value, now, request_id),
        )

        # If resolved, set resolved_at timestamp
        if status_update.status.value == "resolved":
            conn.execute(
                "UPDATE service_requests SET resolved_at = ? WHERE id = ?",
                (now, request_id),
            )

        # If adding notes, update those too
        if status_update.notes:
            conn.execute(
                "UPDATE service_requests SET notes = ? WHERE id = ?",
                (status_update.notes, request_id),
            )

        return conn.execute(
            "SELECT * FROM service_requests WHERE id = ?", (request_id,)
        ).fetchone()


def delete_request(request_id: int) -> bool:
    """Delete a service request by ID."""
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM service_requests WHERE id = ?", (request_id,)
        )
        return cursor.rowcount > 0


def count_requests_by_status() -> dict:
    """Get a count of service requests grouped by status."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) as count FROM service_requests GROUP BY status"
        ).fetchall()
        return {row["status"]: row["count"] for row in rows}
