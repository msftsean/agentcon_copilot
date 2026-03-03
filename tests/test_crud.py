"""
Unit tests for CRUD operations.
Tests the solution implementations directly against the database layer.
These will PASS when participants complete their crud.py implementations
(or when testing against solution/crud.py).
"""

import os

import pytest

from src.models import (
    CategoryEnum,
    PriorityEnum,
    ServiceRequestCreate,
    StatusEnum,
    StatusUpdate,
)


@pytest.fixture(autouse=True)
def isolate_db(tmp_path):
    """Use a fresh temp database for each test."""
    test_db = str(tmp_path / "test.db")
    os.environ["DATABASE_URL"] = test_db
    import src.database
    src.database.DATABASE_URL = test_db
    src.database.init_db()
    yield


@pytest.fixture
def sample_create():
    return ServiceRequestCreate(
        title="Pothole on Main Street",
        description="Large pothole near the intersection of Main and Oak, approximately 2 feet wide",
        category=CategoryEnum.roads,
        priority=PriorityEnum.high,
        citizen_name="Jane Smith",
        citizen_email="jane.smith@example.com",
        address="123 Main Street, Anytown, ST 12345",
        phone="555-123-4567",
    )


@pytest.fixture
def second_request():
    return ServiceRequestCreate(
        title="Broken Swing at Central Park",
        description="The swing set has a broken chain making it unsafe for children to use",
        category=CategoryEnum.parks,
        priority=PriorityEnum.medium,
        citizen_name="Bob Jones",
        citizen_email="bob@example.com",
        address="Central Park, West Entrance",
        phone="555-987-6543",
    )


# ─── create_request ─────────────────────────────────────────────────────────


class TestCreateRequest:
    def test_creates_and_returns_dict(self, sample_create):
        from src.crud import create_request
        result = create_request(sample_create)
        assert result is not None
        assert isinstance(result, dict)

    def test_assigns_auto_id(self, sample_create):
        from src.crud import create_request
        result = create_request(sample_create)
        assert "id" in result
        assert result["id"] >= 1

    def test_sets_default_status_pending(self, sample_create):
        from src.crud import create_request
        result = create_request(sample_create)
        assert result["status"] == "pending"

    def test_sets_created_at(self, sample_create):
        from src.crud import create_request
        result = create_request(sample_create)
        assert result["created_at"] is not None

    def test_stores_all_fields(self, sample_create):
        from src.crud import create_request
        result = create_request(sample_create)
        assert result["title"] == "Pothole on Main Street"
        assert result["category"] == "roads"
        assert result["priority"] == "high"
        assert result["citizen_name"] == "Jane Smith"
        assert result["citizen_email"] == "jane.smith@example.com"
        assert result["address"] == "123 Main Street, Anytown, ST 12345"
        assert result["phone"] == "555-123-4567"

    def test_sequential_ids(self, sample_create, second_request):
        from src.crud import create_request
        r1 = create_request(sample_create)
        r2 = create_request(second_request)
        assert r2["id"] == r1["id"] + 1


# ─── get_request_by_id ──────────────────────────────────────────────────────


class TestGetRequestById:
    def test_retrieves_existing_request(self, sample_create):
        from src.crud import create_request, get_request_by_id
        created = create_request(sample_create)
        result = get_request_by_id(created["id"])
        assert result is not None
        assert result["id"] == created["id"]
        assert result["title"] == created["title"]

    def test_returns_none_for_missing(self):
        from src.crud import get_request_by_id
        result = get_request_by_id(99999)
        assert result is None

    def test_returns_none_for_zero_id(self):
        from src.crud import get_request_by_id
        result = get_request_by_id(0)
        assert result is None


# ─── get_all_requests ────────────────────────────────────────────────────────


class TestGetAllRequests:
    def test_empty_database_returns_empty_list(self):
        from src.crud import get_all_requests
        result = get_all_requests()
        assert result == []

    def test_returns_all_requests(self, sample_create, second_request):
        from src.crud import create_request, get_all_requests
        create_request(sample_create)
        create_request(second_request)
        result = get_all_requests()
        assert len(result) == 2

    def test_filter_by_status(self, sample_create):
        from src.crud import create_request, get_all_requests
        create_request(sample_create)
        result = get_all_requests(status="pending")
        assert len(result) == 1
        result = get_all_requests(status="resolved")
        assert len(result) == 0

    def test_filter_by_category(self, sample_create, second_request):
        from src.crud import create_request, get_all_requests
        create_request(sample_create)
        create_request(second_request)
        result = get_all_requests(category="roads")
        assert len(result) == 1
        assert result[0]["category"] == "roads"

    def test_filter_by_status_and_category(self, sample_create, second_request):
        from src.crud import create_request, get_all_requests
        create_request(sample_create)
        create_request(second_request)
        result = get_all_requests(status="pending", category="parks")
        assert len(result) == 1
        assert result[0]["category"] == "parks"

    def test_pagination_limit(self, sample_create):
        from src.crud import create_request, get_all_requests
        for i in range(5):
            req = ServiceRequestCreate(
                title=f"Request {i} for pagination test",
                description=f"Description for request number {i} in pagination test",
                category=CategoryEnum.roads,
                citizen_name="User",
                citizen_email="u@example.com",
                address="123 Test St, Anytown",
            )
            create_request(req)
        result = get_all_requests(limit=3)
        assert len(result) == 3

    def test_pagination_skip(self, sample_create):
        from src.crud import create_request, get_all_requests
        for i in range(5):
            req = ServiceRequestCreate(
                title=f"Request {i} for skip test",
                description=f"Description for request number {i} in skip test",
                category=CategoryEnum.roads,
                citizen_name="User",
                citizen_email="u@example.com",
                address="123 Test St, Anytown",
            )
            create_request(req)
        all_results = get_all_requests()
        skip_results = get_all_requests(skip=2)
        assert len(skip_results) == 3
        assert skip_results[0]["id"] == all_results[2]["id"]


# ─── update_request_status ───────────────────────────────────────────────────


class TestUpdateRequestStatus:
    def test_updates_status(self, sample_create):
        from src.crud import create_request, update_request_status
        created = create_request(sample_create)
        update = StatusUpdate(status=StatusEnum.in_progress)
        result = update_request_status(created["id"], update)
        assert result is not None
        assert result["status"] == "in_progress"

    def test_sets_updated_at(self, sample_create):
        """This test catches the intentional bug in starter code."""
        from src.crud import create_request, update_request_status
        created = create_request(sample_create)
        update = StatusUpdate(status=StatusEnum.in_progress)
        result = update_request_status(created["id"], update)
        # BUG DETECTOR: starter code doesn't set updated_at
        assert result["updated_at"] is not None, \
            "BUG: updated_at should be set when status changes"

    def test_sets_resolved_at_when_resolved(self, sample_create):
        """This test catches the intentional bug in starter code."""
        from src.crud import create_request, update_request_status
        created = create_request(sample_create)
        update = StatusUpdate(status=StatusEnum.resolved, notes="Fixed it")
        result = update_request_status(created["id"], update)
        assert result["resolved_at"] is not None, \
            "BUG: resolved_at should be set when status is resolved"

    def test_adds_notes(self, sample_create):
        from src.crud import create_request, update_request_status
        created = create_request(sample_create)
        update = StatusUpdate(status=StatusEnum.in_progress, notes="Assigned to crew")
        result = update_request_status(created["id"], update)
        assert result["notes"] == "Assigned to crew"

    def test_returns_none_for_missing_id(self):
        from src.crud import update_request_status
        update = StatusUpdate(status=StatusEnum.in_progress)
        result = update_request_status(99999, update)
        assert result is None


# ─── delete_request ──────────────────────────────────────────────────────────


class TestDeleteRequest:
    def test_deletes_existing_request(self, sample_create):
        from src.crud import create_request, delete_request, get_request_by_id
        created = create_request(sample_create)
        result = delete_request(created["id"])
        assert result is True
        assert get_request_by_id(created["id"]) is None

    def test_returns_false_for_missing_id(self):
        from src.crud import delete_request
        result = delete_request(99999)
        assert result is False

    def test_only_deletes_target(self, sample_create, second_request):
        from src.crud import create_request, delete_request, get_all_requests
        r1 = create_request(sample_create)
        create_request(second_request)
        delete_request(r1["id"])
        remaining = get_all_requests()
        assert len(remaining) == 1
