"""
Unit tests for Pydantic models — validation, sanitization, and enums.
These tests run against the COMPLETE models module (no stubs).
"""

import pytest
from pydantic import ValidationError

from src.models import (
    CategoryEnum,
    PriorityEnum,
    ServiceRequestCreate,
    ServiceRequestResponse,
    ServiceRequestUpdate,
    StatusEnum,
    StatusUpdate,
)


class TestStatusEnum:
    def test_valid_statuses(self):
        assert StatusEnum.pending.value == "pending"
        assert StatusEnum.in_progress.value == "in_progress"
        assert StatusEnum.resolved.value == "resolved"
        assert StatusEnum.closed.value == "closed"

    def test_all_statuses_covered(self):
        assert len(StatusEnum) == 4


class TestPriorityEnum:
    def test_valid_priorities(self):
        assert PriorityEnum.low.value == "low"
        assert PriorityEnum.medium.value == "medium"
        assert PriorityEnum.high.value == "high"
        assert PriorityEnum.critical.value == "critical"

    def test_all_priorities_covered(self):
        assert len(PriorityEnum) == 4


class TestCategoryEnum:
    def test_valid_categories(self):
        expected = {"roads", "utilities", "parks", "sanitation", "other"}
        actual = {c.value for c in CategoryEnum}
        assert actual == expected


class TestServiceRequestCreate:
    @pytest.fixture
    def valid_data(self):
        return {
            "title": "Pothole on Main Street",
            "description": "Large pothole near Main and Oak, approximately 2 feet wide",
            "category": "roads",
            "priority": "high",
            "citizen_name": "Jane Smith",
            "citizen_email": "jane.smith@example.com",
            "address": "123 Main Street, Anytown, ST 12345",
            "phone": "555-123-4567",
        }

    def test_valid_request_creates_successfully(self, valid_data):
        req = ServiceRequestCreate(**valid_data)
        assert req.title == "Pothole on Main Street"
        assert req.category == CategoryEnum.roads
        assert req.priority == PriorityEnum.high

    def test_default_priority_is_medium(self, valid_data):
        del valid_data["priority"]
        req = ServiceRequestCreate(**valid_data)
        assert req.priority == PriorityEnum.medium

    def test_phone_is_optional(self, valid_data):
        del valid_data["phone"]
        req = ServiceRequestCreate(**valid_data)
        assert req.phone is None

    def test_title_too_short(self, valid_data):
        valid_data["title"] = "ab"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_title_at_minimum_length(self, valid_data):
        valid_data["title"] = "abc"
        req = ServiceRequestCreate(**valid_data)
        assert req.title == "abc"

    def test_title_too_long(self, valid_data):
        valid_data["title"] = "a" * 201
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_description_too_short(self, valid_data):
        valid_data["description"] = "short"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_description_at_minimum_length(self, valid_data):
        valid_data["description"] = "a" * 10
        req = ServiceRequestCreate(**valid_data)
        assert len(req.description) == 10

    def test_invalid_email_rejected(self, valid_data):
        valid_data["citizen_email"] = "not-an-email"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_email_without_domain_rejected(self, valid_data):
        valid_data["citizen_email"] = "user@"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_valid_email_accepted(self, valid_data):
        valid_data["citizen_email"] = "test@government.gov"
        req = ServiceRequestCreate(**valid_data)
        assert req.citizen_email == "test@government.gov"

    def test_phone_too_few_digits(self, valid_data):
        valid_data["phone"] = "12345"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_phone_too_many_digits(self, valid_data):
        valid_data["phone"] = "1" * 16
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_phone_with_formatting_accepted(self, valid_data):
        valid_data["phone"] = "(555) 123-4567"
        req = ServiceRequestCreate(**valid_data)
        assert req.phone is not None

    def test_phone_international_format(self, valid_data):
        valid_data["phone"] = "+1-555-123-4567"
        req = ServiceRequestCreate(**valid_data)
        assert req.phone is not None

    # ─── XSS Sanitization ───────────────────────────────────────────────

    def test_xss_script_tag_stripped_from_title(self, valid_data):
        valid_data["title"] = '<script>alert("xss")</script>Pothole Report'
        req = ServiceRequestCreate(**valid_data)
        assert "<script>" not in req.title
        assert "</script>" not in req.title
        assert "Pothole Report" in req.title

    def test_xss_img_onerror_stripped(self, valid_data):
        valid_data["description"] = 'A real problem <img src=x onerror=alert(1)> needs fixing urgently'
        req = ServiceRequestCreate(**valid_data)
        assert "onerror=" not in req.description

    def test_xss_javascript_protocol_stripped(self, valid_data):
        valid_data["title"] = "javascript:alert(1)//Fix this road"
        req = ServiceRequestCreate(**valid_data)
        assert "javascript:" not in req.title

    def test_xss_event_handler_stripped(self, valid_data):
        valid_data["address"] = '123 Main St onmouseover="steal()" Anytown'
        req = ServiceRequestCreate(**valid_data)
        assert "onmouseover=" not in req.address

    def test_xss_nested_tags_stripped(self, valid_data):
        valid_data["description"] = '<div><b>Bold</b> and <i>italic</i> and a long enough description here</div>'
        req = ServiceRequestCreate(**valid_data)
        assert "<div>" not in req.description
        assert "<b>" not in req.description

    def test_citizen_name_sanitized(self, valid_data):
        valid_data["citizen_name"] = '<script>document.cookie</script>John'
        req = ServiceRequestCreate(**valid_data)
        assert "<script>" not in req.citizen_name

    # ─── Missing Required Fields ─────────────────────────────────────────

    def test_missing_title_rejected(self, valid_data):
        del valid_data["title"]
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_missing_description_rejected(self, valid_data):
        del valid_data["description"]
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_missing_citizen_name_rejected(self, valid_data):
        del valid_data["citizen_name"]
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_missing_email_rejected(self, valid_data):
        del valid_data["citizen_email"]
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_missing_category_rejected(self, valid_data):
        del valid_data["category"]
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_missing_address_rejected(self, valid_data):
        del valid_data["address"]
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    # ─── Invalid Enum Values ────────────────────────────────────────────

    def test_invalid_category_rejected(self, valid_data):
        valid_data["category"] = "traffic"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)

    def test_invalid_priority_rejected(self, valid_data):
        valid_data["priority"] = "urgent"
        with pytest.raises(ValidationError):
            ServiceRequestCreate(**valid_data)


class TestStatusUpdate:
    def test_valid_status_update(self):
        update = StatusUpdate(status=StatusEnum.in_progress)
        assert update.status == StatusEnum.in_progress
        assert update.notes is None

    def test_status_update_with_notes(self):
        update = StatusUpdate(
            status=StatusEnum.resolved,
            notes="Fixed by road crew on Tuesday",
        )
        assert update.notes == "Fixed by road crew on Tuesday"

    def test_invalid_status_value(self):
        with pytest.raises(ValidationError):
            StatusUpdate(status="invalid_status")

    def test_notes_max_length(self):
        with pytest.raises(ValidationError):
            StatusUpdate(status=StatusEnum.pending, notes="x" * 501)


class TestServiceRequestResponse:
    def test_response_model_accepts_valid_data(self):
        data = {
            "id": 1,
            "title": "Test",
            "description": "Test description",
            "category": "roads",
            "status": "pending",
            "priority": "medium",
            "citizen_name": "Test User",
            "citizen_email": "test@example.com",
            "address": "123 Test St",
            "created_at": "2024-01-01T00:00:00",
        }
        resp = ServiceRequestResponse(**data)
        assert resp.id == 1
        assert resp.phone is None
        assert resp.updated_at is None

    def test_response_model_with_optional_fields(self):
        data = {
            "id": 1,
            "title": "Test",
            "description": "Test description",
            "category": "roads",
            "status": "resolved",
            "priority": "high",
            "citizen_name": "Test User",
            "citizen_email": "test@example.com",
            "address": "123 Test St",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-02T00:00:00",
            "resolved_at": "2024-01-02T00:00:00",
            "assigned_to": "Road Crew A",
            "notes": "Fixed",
        }
        resp = ServiceRequestResponse(**data)
        assert resp.resolved_at is not None
        assert resp.assigned_to == "Road Crew A"


class TestServiceRequestUpdate:
    def test_all_fields_optional(self):
        update = ServiceRequestUpdate()
        assert update.title is None
        assert update.description is None
        assert update.category is None

    def test_partial_update(self):
        update = ServiceRequestUpdate(priority=PriorityEnum.critical)
        assert update.priority == PriorityEnum.critical
        assert update.title is None
