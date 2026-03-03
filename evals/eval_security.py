"""
Security Evaluation Suite for the City Service Request Tracker.

Tests the application against common attack vectors from OWASP Top 10:
- XSS (Cross-Site Scripting)
- SQL Injection
- Input boundary attacks

Run with: pytest evals/eval_security.py -v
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


def _make_request(**overrides):
    base = {
        "title": "Valid Title for Testing",
        "description": "This is a valid description that meets the minimum length requirement",
        "category": "roads",
        "priority": "medium",
        "citizen_name": "Test User",
        "citizen_email": "test@example.com",
        "address": "123 Test Street, Testville, TS 12345",
    }
    base.update(overrides)
    return base


class TestXSSPrevention:
    """OWASP A03:2021 — Cross-Site Scripting prevention."""

    XSS_PAYLOADS = [
        '<script>alert("XSS")</script>',
        '<img src=x onerror=alert(1)>',
        '<svg onload=alert(1)>',
        'javascript:alert(document.cookie)',
        '<body onload=alert(1)>',
        '<input onfocus=alert(1) autofocus>',
        '<a href="javascript:alert(1)">click</a>',
        '"><script>alert(String.fromCharCode(88,83,83))</script>',
    ]

    @pytest.mark.parametrize("payload", XSS_PAYLOADS)
    def test_xss_stripped_from_title(self, client, payload):
        safe_title = payload + "Safe Title Text"
        req = _make_request(title=safe_title)
        response = client.post("/requests", json=req)
        if response.status_code == 201:
            data = response.json()
            assert "<script>" not in data["title"].lower()
            assert "javascript:" not in data["title"].lower()
            assert "onerror=" not in data["title"].lower()
            assert "onload=" not in data["title"].lower()
            assert "onfocus=" not in data["title"].lower()

    @pytest.mark.parametrize("payload", XSS_PAYLOADS)
    def test_xss_stripped_from_description(self, client, payload):
        safe_desc = "Description with attack vector: " + payload + " and more text here"
        req = _make_request(description=safe_desc)
        response = client.post("/requests", json=req)
        if response.status_code == 201:
            data = response.json()
            assert "<script>" not in data["description"].lower()
            assert "javascript:" not in data["description"].lower()

    def test_xss_stripped_from_citizen_name(self, client):
        req = _make_request(citizen_name='<script>steal()</script>John Doe')
        response = client.post("/requests", json=req)
        if response.status_code == 201:
            assert "<script>" not in response.json()["citizen_name"]

    def test_xss_stripped_from_address(self, client):
        req = _make_request(address='123 Main St <img src=x onerror=alert(1)> Anytown ST 12345')
        response = client.post("/requests", json=req)
        if response.status_code == 201:
            assert "onerror=" not in response.json()["address"]


class TestSQLInjectionPrevention:
    """OWASP A03:2021 — SQL Injection prevention."""

    SQL_PAYLOADS = [
        "'; DROP TABLE service_requests; --",
        "1 OR 1=1",
        "1'; SELECT * FROM service_requests; --",
        "1 UNION SELECT * FROM sqlite_master",
    ]

    @pytest.mark.parametrize("payload", SQL_PAYLOADS)
    def test_sql_injection_in_title(self, client, payload):
        req = _make_request(title=payload if len(payload) >= 3 else "xx" + payload)
        response = client.post("/requests", json=req)
        if response.status_code == 201:
            data = response.json()
            assert data["title"] is not None

    def test_sql_injection_in_query_params(self, client):
        response = client.get("/requests?status=pending' OR '1'='1")
        assert response.status_code in (200, 422)
        if response.status_code == 200:
            assert isinstance(response.json(), list)

    def test_table_survives_injection(self, client):
        for payload in self.SQL_PAYLOADS:
            req = _make_request(title=payload if len(payload) >= 3 else "xx" + payload)
            client.post("/requests", json=req)
        from src.database import get_db
        with get_db() as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='service_requests'"
            ).fetchall()
            assert len(tables) == 1


class TestInputBoundaries:
    def test_title_at_exact_max_length(self, client):
        req = _make_request(title="A" * 200)
        response = client.post("/requests", json=req)
        assert response.status_code == 201

    def test_title_exceeds_max_length(self, client):
        req = _make_request(title="A" * 201)
        response = client.post("/requests", json=req)
        assert response.status_code == 422

    def test_description_at_exact_min_length(self, client):
        req = _make_request(description="A" * 10)
        response = client.post("/requests", json=req)
        assert response.status_code == 201

    def test_description_below_min_length(self, client):
        req = _make_request(description="short")
        response = client.post("/requests", json=req)
        assert response.status_code == 422

    def test_unicode_input_handled(self, client):
        req = _make_request(
            title="Pothole at Rue de l'\u00c9glise",
            description="Gro\u00dfe Stra\u00dfensch\u00e4den in der N\u00e4he des Rathauses m\u00fcssen repariert werden",
            citizen_name="O'Brien-M\u00fcller",
        )
        response = client.post("/requests", json=req)
        assert response.status_code == 201

    def test_empty_body_rejected(self, client):
        response = client.post("/requests", json={})
        assert response.status_code == 422

    def test_null_required_field_rejected(self, client):
        req = _make_request(title=None)
        response = client.post("/requests", json=req)
        assert response.status_code == 422


class TestEnumFuzzing:
    INVALID_CATEGORIES = ["traffic", "housing", "ROADS", "", " ", "null"]
    INVALID_STATUSES = ["open", "completed", "PENDING", "", "null"]
    INVALID_PRIORITIES = ["urgent", "p1", "HIGH", "", "none"]

    @pytest.mark.parametrize("cat", INVALID_CATEGORIES)
    def test_invalid_category_rejected(self, client, cat):
        req = _make_request(category=cat)
        response = client.post("/requests", json=req)
        assert response.status_code == 422

    @pytest.mark.parametrize("status", INVALID_STATUSES)
    def test_invalid_status_in_update_rejected(self, client, status):
        response = client.patch("/requests/1/status", json={"status": status})
        assert response.status_code in (404, 422)

    @pytest.mark.parametrize("pri", INVALID_PRIORITIES)
    def test_invalid_priority_rejected(self, client, pri):
        req = _make_request(priority=pri)
        response = client.post("/requests", json=req)
        assert response.status_code == 422
