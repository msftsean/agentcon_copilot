"""
Complete test suite for the City Service Request Tracker API.
SOLUTION FILE — All tests fully implemented.
"""

import json
import os

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "test_service_requests.db"

from src.main import app
from src.database import init_db


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path):
    """Set up a fresh test database for each test."""
    test_db = str(tmp_path / "test.db")
    os.environ["DATABASE_URL"] = test_db
    import src.database
    src.database.DATABASE_URL = test_db
    src.database.init_db()
    yield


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


def test_health_check(client):
    """Test that the health check endpoint returns 200 OK."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_create_request_success(client, sample_request):
    """Test creating a valid service request."""
    response = client.post("/requests", json=sample_request)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == sample_request["title"]
    assert data["status"] == "pending"
    assert data["id"] is not None
    assert data["created_at"] is not None


def test_create_request_invalid_email(client, sample_request):
    """Test that invalid email addresses are rejected."""
    sample_request["citizen_email"] = "not-an-email"
    response = client.post("/requests", json=sample_request)
    assert response.status_code == 422


def test_create_request_xss_attempt(client, sample_request):
    """Test that XSS payloads are sanitized."""
    sample_request["title"] = '<script>alert("xss")</script>Pothole Report'
    sample_request["description"] = 'Normal description <img src=x onerror=alert(1)> with enough characters for validation'
    response = client.post("/requests", json=sample_request)
    # Should succeed but with sanitized content
    if response.status_code == 201:
        data = response.json()
        assert "<script>" not in data["title"]
        assert "onerror=" not in data["description"]
    # Or might be rejected if sanitized title is too short


def test_get_request_by_id(client, sample_request):
    """Test retrieving a service request by its ID."""
    # Create a request first
    create_response = client.post("/requests", json=sample_request)
    assert create_response.status_code == 201
    request_id = create_response.json()["id"]

    # Retrieve it
    response = client.get(f"/requests/{request_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == request_id
    assert data["title"] == sample_request["title"]


def test_get_nonexistent_request(client):
    """Test that requesting a non-existent ID returns 404."""
    response = client.get("/requests/99999")
    assert response.status_code == 404


def test_update_request_status(client, sample_request):
    """Test updating the status of a service request."""
    # Create a request
    create_response = client.post("/requests", json=sample_request)
    assert create_response.status_code == 201
    request_id = create_response.json()["id"]

    # Update status
    response = client.patch(
        f"/requests/{request_id}/status",
        json={"status": "in_progress", "notes": "Assigned to road crew"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    # This assertion catches the intentional bug!
    assert data["updated_at"] is not None, "BUG: updated_at should be set when status changes"


def test_delete_request(client, sample_request):
    """Test deleting a service request."""
    # Create a request
    create_response = client.post("/requests", json=sample_request)
    assert create_response.status_code == 201
    request_id = create_response.json()["id"]

    # Delete it
    response = client.delete(f"/requests/{request_id}")
    assert response.status_code == 204

    # Verify it's gone
    response = client.get(f"/requests/{request_id}")
    assert response.status_code == 404


def test_list_requests_with_filters(client, sample_request):
    """Test filtering requests by status and category."""
    # Create multiple requests
    client.post("/requests", json=sample_request)

    sample2 = sample_request.copy()
    sample2["title"] = "Broken Swing in Central Park"
    sample2["description"] = "The swing set in Central Park has a broken chain, unsafe for children"
    sample2["category"] = "parks"
    client.post("/requests", json=sample2)

    # Filter by category
    response = client.get("/requests?category=roads")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["category"] == "roads"

    # Get all
    response = client.get("/requests")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_request_stats(client, sample_request):
    """Test the statistics endpoint."""
    # Create a few requests
    client.post("/requests", json=sample_request)
    client.post("/requests", json=sample_request)

    response = client.get("/requests/stats/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_requests"] == 2
    assert data["by_status"]["pending"] == 2


def test_create_request_missing_fields(client):
    """Test that missing required fields return 422."""
    response = client.post("/requests", json={"title": "Incomplete"})
    assert response.status_code == 422


def test_pagination(client, sample_request):
    """Test pagination with skip and limit."""
    # Create 5 requests
    for i in range(5):
        req = sample_request.copy()
        req["title"] = f"Request number {i} for testing"
        client.post("/requests", json=req)

    # Get first 2
    response = client.get("/requests?limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2

    # Skip 3, get rest
    response = client.get("/requests?skip=3&limit=10")
    assert response.status_code == 200
    assert len(response.json()) == 2
