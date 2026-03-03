"""
CRUD operations for the City Service Request Tracker.

This module contains database operations for managing service requests.
Participants will implement these functions using GitHub Copilot.

EXERCISE 1: Use Copilot to generate the implementations!
- Write descriptive comments above each function
- Let Copilot suggest the implementation
- Tab to accept, Alt+] for alternatives
"""

from datetime import datetime
from typing import Optional

from src.database import get_db
from src.models import ServiceRequestCreate, StatusUpdate


def create_request(request: ServiceRequestCreate) -> dict:
    """
    Create a new service request in the database.

    Insert all fields from the ServiceRequestCreate model into the
    service_requests table. The database will auto-generate the id
    and created_at timestamp.

    Args:
        request: Validated service request data.

    Returns:
        The newly created service request as a dictionary.
    """
    # TODO: Use Copilot to implement this function
    # Hint: Use parameterized INSERT query with get_db()
    # Don't forget to return the created request with its new ID
    pass


def get_request_by_id(request_id: int) -> Optional[dict]:
    """
    Retrieve a single service request by its ID.

    Args:
        request_id: The unique identifier of the request.

    Returns:
        The service request as a dictionary, or None if not found.
    """
    # TODO: Use Copilot to implement this function
    # Hint: SELECT * FROM service_requests WHERE id = ?
    pass


def get_all_requests(
    status: Optional[str] = None,
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> list[dict]:
    """
    Retrieve all service requests with optional filtering and pagination.

    Supports filtering by status and/or category, with pagination
    via skip (offset) and limit parameters.

    Args:
        status: Optional status filter (e.g., "pending", "resolved").
        category: Optional category filter (e.g., "roads", "parks").
        skip: Number of records to skip (for pagination).
        limit: Maximum number of records to return.

    Returns:
        A list of service request dictionaries.
    """
    # TODO: Use Copilot to implement this function
    # Hint: Build a dynamic query with WHERE clauses based on filters
    # Remember to use parameterized queries to prevent SQL injection!
    pass


def update_request_status(request_id: int, status_update: StatusUpdate) -> Optional[dict]:
    """
    Update the status of a service request.

    Updates the status field, sets the updated_at timestamp,
    and if the new status is 'resolved', sets resolved_at.

    Args:
        request_id: The ID of the request to update.
        status_update: The new status and optional notes.

    Returns:
        The updated service request, or None if not found.
    """
    # BUG: Can you spot what's wrong with this implementation?
    # Hint: Something important is missing when updating...
    with get_db() as conn:
        # Check if request exists
        existing = conn.execute(
            "SELECT * FROM service_requests WHERE id = ?", (request_id,)
        ).fetchone()

        if not existing:
            return None

        # Update the status (but there's a bug here!)
        conn.execute(
            "UPDATE service_requests SET status = ? WHERE id = ?",
            (status_update.status.value, request_id),
        )

        # If adding notes, update those too
        if status_update.notes:
            conn.execute(
                "UPDATE service_requests SET notes = ? WHERE id = ?",
                (status_update.notes, request_id),
            )

        # Return the updated request
        return conn.execute(
            "SELECT * FROM service_requests WHERE id = ?", (request_id,)
        ).fetchone()


def delete_request(request_id: int) -> bool:
    """
    Delete a service request by ID.

    Args:
        request_id: The ID of the request to delete.

    Returns:
        True if the request was deleted, False if not found.
    """
    # TODO: Use Copilot to implement this function
    # Hint: DELETE FROM service_requests WHERE id = ?
    # Check cursor.rowcount to see if a row was actually deleted
    pass


def count_requests_by_status() -> dict:
    """
    Get a count of service requests grouped by status.

    Returns a summary of how many requests are in each status,
    useful for dashboard analytics.

    Returns:
        Dictionary with status as key and count as value.
        Example: {"pending": 5, "in_progress": 3, "resolved": 10}
    """
    # TODO: Use Copilot to implement this function
    # Hint: Use GROUP BY with COUNT(*) in your SQL query
    pass
