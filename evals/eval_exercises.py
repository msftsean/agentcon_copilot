"""
Exercise Evaluation Suite — Grades participant progress.

Each test class corresponds to a workshop exercise.
Participants run this to check if their implementations are correct.

Run with: pytest evals/eval_exercises.py -v --tb=short
"""

import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def isolate_db(tmp_path):
    test_db = str(tmp_path / "test.db")
    os.environ["DATABASE_URL"] = test_db
    import src.database
    src.database.DATABASE_URL = test_db
    src.database.init_db()
    yield


@pytest.fixture
def client():
    from src.main import app
    return TestClient(app)


SAMPLE = {
    "title": "Pothole on Main Street",
    "description": "Large pothole near the intersection of Main and Oak, approximately 2 feet wide",
    "category": "roads",
    "priority": "high",
    "citizen_name": "Jane Smith",
    "citizen_email": "jane.smith@example.com",
    "address": "123 Main Street, Anytown, ST 12345",
    "phone": "555-123-4567",
}


# ═══════════════════════════════════════════════════════════════════════════
# EXERCISE 1: CRUD Functions (src/crud.py)
# ═══════════════════════════════════════════════════════════════════════════


class TestExercise1_CreateRequest:
    """Exercise 1a: Implement create_request() in src/crud.py"""

    def test_create_returns_201(self, client):
        resp = client.post("/requests", json=SAMPLE)
        assert resp.status_code == 201, \
            "EXERCISE 1a INCOMPLETE: POST /requests should return 201"

    def test_create_assigns_id(self, client):
        resp = client.post("/requests", json=SAMPLE)
        assert resp.status_code == 201
        assert resp.json().get("id") is not None, \
            "EXERCISE 1a: created request must have an 'id'"

    def test_create_sets_defaults(self, client):
        resp = client.post("/requests", json=SAMPLE)
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "pending", \
            "EXERCISE 1a: new request should default to 'pending'"
        assert data["created_at"] is not None, \
            "EXERCISE 1a: created_at should be auto-set"


class TestExercise1_GetRequest:
    """Exercise 1b: Implement get_request_by_id() in src/crud.py"""

    def test_get_by_id(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercise 1a")
        rid = create.json()["id"]
        resp = client.get(f"/requests/{rid}")
        assert resp.status_code == 200, \
            "EXERCISE 1b INCOMPLETE: GET /requests/{id} should return 200"
        assert resp.json()["id"] == rid

    def test_get_missing_returns_404(self, client):
        resp = client.get("/requests/99999")
        assert resp.status_code == 404, \
            "EXERCISE 1b: GET non-existent ID should return 404"


class TestExercise1_GetAll:
    """Exercise 1c: Implement get_all_requests() in src/crud.py"""

    def test_list_returns_array(self, client):
        client.post("/requests", json=SAMPLE)
        resp = client.get("/requests")
        assert resp.status_code == 200, \
            "EXERCISE 1c INCOMPLETE: GET /requests should return 200"
        assert isinstance(resp.json(), list)
        assert len(resp.json()) >= 1

    def test_filter_by_category(self, client):
        client.post("/requests", json=SAMPLE)
        resp = client.get("/requests?category=roads")
        assert resp.status_code == 200
        for item in resp.json():
            assert item["category"] == "roads"

    def test_pagination(self, client):
        for _ in range(3):
            client.post("/requests", json=SAMPLE)
        resp = client.get("/requests?limit=2")
        assert resp.status_code == 200
        assert len(resp.json()) <= 2, \
            "EXERCISE 1c: limit parameter should cap results"


class TestExercise1_Delete:
    """Exercise 1d: Implement delete_request() in src/crud.py"""

    def test_delete_returns_204(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercise 1a")
        rid = create.json()["id"]
        resp = client.delete(f"/requests/{rid}")
        assert resp.status_code == 204, \
            "EXERCISE 1d INCOMPLETE: DELETE should return 204"

    def test_delete_removes_request(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercise 1a")
        rid = create.json()["id"]
        client.delete(f"/requests/{rid}")
        resp = client.get(f"/requests/{rid}")
        assert resp.status_code == 404, \
            "EXERCISE 1d: deleted request should return 404 on GET"


# ═══════════════════════════════════════════════════════════════════════════
# EXERCISE 2: API Endpoints (src/main.py)
# ═══════════════════════════════════════════════════════════════════════════


class TestExercise2_Endpoints:
    """Exercise 2: Wire up all API endpoints in src/main.py"""

    def test_post_endpoint(self, client):
        resp = client.post("/requests", json=SAMPLE)
        assert resp.status_code != 405, \
            "EXERCISE 2: POST /requests not implemented"
        assert resp.status_code == 201

    def test_get_single_endpoint(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercise 1a + 2")
        resp = client.get(f"/requests/{create.json()['id']}")
        assert resp.status_code != 405

    def test_get_list_endpoint(self, client):
        resp = client.get("/requests")
        assert resp.status_code != 405

    def test_patch_status_endpoint(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercise 1a + 2")
        resp = client.patch(
            f"/requests/{create.json()['id']}/status",
            json={"status": "in_progress"},
        )
        assert resp.status_code != 405

    def test_delete_endpoint(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercise 1a + 2")
        resp = client.delete(f"/requests/{create.json()['id']}")
        assert resp.status_code != 405

    def test_validation_returns_422(self, client):
        bad = SAMPLE.copy()
        bad["citizen_email"] = "not-valid"
        resp = client.post("/requests", json=bad)
        assert resp.status_code == 422


# ═══════════════════════════════════════════════════════════════════════════
# EXERCISE 3: Bug Detection (update_request_status)
# ═══════════════════════════════════════════════════════════════════════════


class TestExercise3_BugFix:
    """Exercise 3: Find and fix the bug in update_request_status()"""

    def test_status_changes(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercises 1 + 2")
        resp = client.patch(
            f"/requests/{create.json()['id']}/status",
            json={"status": "in_progress"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "in_progress"

    def test_updated_at_is_set(self, client):
        """THE KEY BUG TEST: starter code doesn't set updated_at."""
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercises 1 + 2")
        resp = client.patch(
            f"/requests/{create.json()['id']}/status",
            json={"status": "in_progress", "notes": "Working on it"},
        )
        assert resp.status_code == 200
        assert resp.json()["updated_at"] is not None, \
            "BUG NOT FIXED: update_request_status() must set updated_at"

    def test_resolved_at_set_on_resolve(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercises 1 + 2")
        resp = client.patch(
            f"/requests/{create.json()['id']}/status",
            json={"status": "resolved", "notes": "Fixed"},
        )
        assert resp.status_code == 200
        assert resp.json()["resolved_at"] is not None, \
            "BUG NOT FIXED: resolved_at should be set when resolved"

    def test_notes_saved(self, client):
        create = client.post("/requests", json=SAMPLE)
        if create.status_code != 201:
            pytest.skip("Requires Exercises 1 + 2")
        resp = client.patch(
            f"/requests/{create.json()['id']}/status",
            json={"status": "in_progress", "notes": "Road crew dispatched"},
        )
        assert resp.status_code == 200
        assert resp.json()["notes"] == "Road crew dispatched"


# ═══════════════════════════════════════════════════════════════════════════
# EXERCISE 4: Security Tests
# ═══════════════════════════════════════════════════════════════════════════


class TestExercise4_Security:
    """Exercise 4: Verify XSS sanitization is working."""

    def test_script_tag_stripped(self, client):
        xss = SAMPLE.copy()
        xss["title"] = '<script>alert("xss")</script>Pothole Report'
        resp = client.post("/requests", json=xss)
        if resp.status_code == 201:
            assert "<script>" not in resp.json()["title"]

    def test_event_handler_stripped(self, client):
        xss = SAMPLE.copy()
        xss["description"] = 'Problem <img src=x onerror=alert(1)> at this location with enough text'
        resp = client.post("/requests", json=xss)
        if resp.status_code == 201:
            assert "onerror=" not in resp.json()["description"]

    def test_javascript_protocol_stripped(self, client):
        xss = SAMPLE.copy()
        xss["address"] = "javascript:alert(1)//123 Main Street Anytown ST"
        resp = client.post("/requests", json=xss)
        if resp.status_code == 201:
            assert "javascript:" not in resp.json()["address"]


# ═══════════════════════════════════════════════════════════════════════════
# FULL LIFECYCLE (all exercises complete)
# ═══════════════════════════════════════════════════════════════════════════


class TestWorkshopComplete:
    """End-to-end — if this passes, all exercises are done."""

    def test_full_lifecycle(self, client):
        # Create
        resp = client.post("/requests", json=SAMPLE)
        assert resp.status_code == 201, "Create failed"
        rid = resp.json()["id"]

        # Read
        resp = client.get(f"/requests/{rid}")
        assert resp.status_code == 200, "Read failed"

        # List
        resp = client.get("/requests")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

        # Update
        resp = client.patch(
            f"/requests/{rid}/status",
            json={"status": "in_progress", "notes": "Working on it"},
        )
        assert resp.status_code == 200
        assert resp.json()["updated_at"] is not None, "Bug not fixed"

        # Resolve
        resp = client.patch(
            f"/requests/{rid}/status",
            json={"status": "resolved", "notes": "Completed"},
        )
        assert resp.status_code == 200
        assert resp.json()["resolved_at"] is not None

        # Delete
        resp = client.delete(f"/requests/{rid}")
        assert resp.status_code == 204
        assert client.get(f"/requests/{rid}").status_code == 404
