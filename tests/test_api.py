"""
Test suite for the City Service Request Tracker API.

EXERCISE 3: Complete the test stubs below using GitHub Copilot!

Run tests with:
    pytest tests/ -v

Tips:
    - Use Copilot to generate test implementations
    - Paste error messages into Copilot Chat for debugging
    - Ask Copilot: "Why is this test failing?"
"""

import json
import os

import pytest
from fastapi.testclient import TestClient

# Override database for testing (use in-memory or temp file)
os.environ["DATABASE_URL"] = "test_service_requests.db"

from src.main import app
from src.database import init_db


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path):
    """Set up a fresh test database for each test."""
    test_db = str(tmp_path / "test.db")
    os.environ["DATABASE_URL"] = test_db
    # Re-import to pick up new DATABASE_URL
    import src.database
    src.database.DATABASE_URL = test_db
    src.database.init_db()
    yield
    # Cleanup happens automatically with tmp_path


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_request():
    """Sample valid service request data."""
    return {
        "title": "Pothole on Main Street",
        "description": "Large pothole near the intersection of Main and Oak, approximately 2 feet wide",
        "category": "roads",
        "priority": "high",
        "citizen_name": "Jane Smith",
        "citizen_email": "jane.smith@example.com",
        "address": "123 Main Street, Anytown, ST 12345",
        "phone": "555-123-4567",
    }


# ─── Provided Example Test ──────────────────────────────────────────────────

def test_health_check(client):
    """Test that the health check endpoint returns 200 OK."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


# ─── Exercise 3: Complete These Tests ────────────────────────────────────────

def test_create_request_success(client, sample_request):
    """
    Test creating a valid service request.

    Expected: POST /requests returns 201 with the created request data.
    Verify that id, status ('pending'), and created_at are set.
    """
    # TODO: Use Copilot to implement this test
    pass


def test_create_request_invalid_email(client, sample_request):
    """
    Test that invalid email addresses are rejected.

    Expected: POST /requests with bad email returns 422 validation error.
    """
    # TODO: Use Copilot to implement this test
    # Hint: Modify sample_request["citizen_email"] to an invalid value
    pass


def test_create_request_xss_attempt(client, sample_request):
    """
    Test that XSS payloads are sanitized in input fields.

    Expected: Script tags should be stripped from title/description.
    This is a SECURITY test — important for government applications!
    """
    # TODO: Use Copilot to implement this test
    # Hint: Set title to '<script>alert("xss")</script>Pothole Report'
    # Verify the response title does NOT contain '<script>'
    pass


def test_get_request_by_id(client, sample_request):
    """
    Test retrieving a service request by its ID.

    Expected: GET /requests/{id} returns 200 with the correct data.
    """
    # TODO: Use Copilot to implement this test
    # Hint: First create a request, then GET it by ID
    pass


def test_get_nonexistent_request(client):
    """
    Test that requesting a non-existent ID returns 404.

    Expected: GET /requests/99999 returns 404 Not Found.
    """
    # TODO: Use Copilot to implement this test
    pass


def test_update_request_status(client, sample_request):
    """
    Test updating the status of a service request.

    Expected: PATCH /requests/{id}/status returns 200 with updated status.
    Verify that updated_at timestamp is set after the update.

    NOTE: There's a BUG in the starter code — this test should help you find it!
    """
    # TODO: Use Copilot to implement this test
    # Hint: Create a request, then PATCH its status to "in_progress"
    # Check that updated_at is NOT None after the update
    pass


def test_delete_request(client, sample_request):
    """
    Test deleting a service request.

    Expected: DELETE /requests/{id} returns 204 No Content.
    Subsequent GET should return 404.
    """
    # TODO: Use Copilot to implement this test
    # Hint: Create, delete, then verify it's gone
    pass


# ─── Bonus Tests (if time permits) ──────────────────────────────────────────

def test_list_requests_with_filters(client, sample_request):
    """Test filtering requests by status and category."""
    # TODO: Bonus - implement if time permits
    pass


def test_request_stats(client, sample_request):
    """Test the statistics endpoint."""
    # TODO: Bonus - implement if time permits
    pass
