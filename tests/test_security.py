"""
Unit tests for the security module — sanitization, email validation, JWT, rate limiting.
These tests run against the COMPLETE security module (no stubs).
"""

import time

import pytest

from src.security import (
    DISPOSABLE_DOMAINS,
    RateLimiter,
    create_access_token,
    sanitize_input,
    validate_email_domain,
    verify_token,
)


# ─── Sanitize Input Tests ───────────────────────────────────────────────────


class TestSanitizeInput:
    def test_plain_text_unchanged(self):
        assert sanitize_input("Hello world") == "Hello world"

    def test_empty_string(self):
        assert sanitize_input("") == ""

    def test_strips_script_tags(self):
        result = sanitize_input('<script>alert("xss")</script>Hello')
        assert "<script>" not in result
        assert "alert" not in result
        assert "Hello" in result

    def test_strips_html_tags(self):
        result = sanitize_input("<b>bold</b> and <i>italic</i>")
        assert "<b>" not in result
        assert "<i>" not in result
        assert "bold" in result

    def test_strips_javascript_protocol(self):
        result = sanitize_input("javascript:alert(1)")
        assert "javascript:" not in result

    def test_strips_event_handlers(self):
        result = sanitize_input('onmouseover="steal()" onclick="hack()"')
        assert "onmouseover=" not in result
        assert "onclick=" not in result

    def test_strips_data_protocol(self):
        result = sanitize_input("data:text/html,<script>alert(1)</script>")
        assert "data:" not in result

    def test_strips_nested_script(self):
        result = sanitize_input("<script><script>nested</script></script>")
        assert "<script>" not in result

    def test_case_insensitive_script(self):
        result = sanitize_input('<SCRIPT>alert(1)</SCRIPT>')
        assert "<SCRIPT>" not in result.upper()

    def test_case_insensitive_javascript(self):
        result = sanitize_input("JAVASCRIPT:alert(1)")
        assert "javascript:" not in result.lower()

    def test_multiline_script(self):
        result = sanitize_input("<script>\nalert(1)\n</script>Text")
        assert "<script>" not in result
        assert "Text" in result

    def test_img_tag_stripped(self):
        result = sanitize_input('<img src=x onerror=alert(1)>')
        assert "<img" not in result
        assert "onerror=" not in result

    def test_preserves_whitespace_trimmed(self):
        result = sanitize_input("  hello world  ")
        assert result == "hello world"

    # ─── XSS Attack Vectors (OWASP) ─────────────────────────────────────

    def test_svg_onload(self):
        result = sanitize_input('<svg onload=alert(1)>')
        assert "onload=" not in result

    def test_iframe_injection(self):
        result = sanitize_input('<iframe src="evil.com"></iframe>')
        assert "<iframe" not in result

    def test_event_handler_variations(self):
        handlers = ["onfocus=", "onblur=", "onerror=", "onload=", "onsubmit="]
        for handler in handlers:
            result = sanitize_input(f'<div {handler}"alert(1)">test</div>')
            assert handler not in result


# ─── Email Domain Validation Tests ───────────────────────────────────────────


class TestValidateEmailDomain:
    def test_valid_domain_accepted(self):
        assert validate_email_domain("user@example.com") is True

    def test_government_domain_accepted(self):
        assert validate_email_domain("official@nyc.gov") is True

    def test_disposable_domains_rejected(self):
        for domain in DISPOSABLE_DOMAINS:
            assert validate_email_domain(f"user@{domain}") is False

    def test_case_insensitive(self):
        assert validate_email_domain("user@MAILINATOR.COM") is False
        assert validate_email_domain("user@Tempmail.Com") is False

    def test_similar_but_valid_domain(self):
        assert validate_email_domain("user@notmailinator.com") is True


# ─── JWT Stub Tests ──────────────────────────────────────────────────────────


class TestJwtStubs:
    def test_create_token_returns_string(self):
        token = create_access_token({"sub": "user1"})
        assert isinstance(token, str)
        assert len(token) > 0

    def test_verify_valid_stub_token(self):
        token = create_access_token({"sub": "user1"})
        payload = verify_token(token)
        assert payload is not None
        assert isinstance(payload, dict)

    def test_verify_invalid_token_returns_none(self):
        result = verify_token("invalid-random-token")
        assert result is None


# ─── Rate Limiter Tests ─────────────────────────────────────────────────────


class TestRateLimiter:
    def test_allows_requests_under_limit(self):
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        for _ in range(5):
            assert limiter.is_allowed("client1") is True

    def test_blocks_requests_over_limit(self):
        limiter = RateLimiter(max_requests=3, window_seconds=60)
        for _ in range(3):
            limiter.is_allowed("client1")
        assert limiter.is_allowed("client1") is False

    def test_different_clients_independent(self):
        limiter = RateLimiter(max_requests=2, window_seconds=60)
        limiter.is_allowed("client1")
        limiter.is_allowed("client1")
        # client1 is at limit
        assert limiter.is_allowed("client1") is False
        # client2 is fresh
        assert limiter.is_allowed("client2") is True

    def test_reset_clears_all(self):
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        limiter.is_allowed("client1")
        assert limiter.is_allowed("client1") is False
        limiter.reset("client1")
        assert limiter.is_allowed("client1") is True

    def test_window_expiry(self):
        limiter = RateLimiter(max_requests=1, window_seconds=1)
        assert limiter.is_allowed("client1") is True
        assert limiter.is_allowed("client1") is False
        time.sleep(1.1)
        assert limiter.is_allowed("client1") is True
