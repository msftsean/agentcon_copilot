"""
Security utilities for the City Service Request Tracker.

This module provides authentication stubs, input sanitization,
and rate limiting patterns for discussion during the workshop.

NOTE: These are educational examples. In production, use
established libraries like python-jose, passlib, and
slowapi for these features.
"""

import re
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional


# ─── Input Sanitization ────────────────────────────────────────────────────

def sanitize_input(text: str) -> str:
    """
    Remove potentially dangerous content from user input.

    Strips HTML tags, script content, and event handlers
    to prevent Cross-Site Scripting (XSS) attacks.

    Args:
        text: Raw user input string.

    Returns:
        Sanitized string with dangerous content removed.
    """
    if not text:
        return text

    # Remove script tags and their content
    cleaned = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.IGNORECASE | re.DOTALL)
    # Remove all HTML tags
    cleaned = re.sub(r"<[^>]*>", "", cleaned)
    # Remove javascript: protocol
    cleaned = re.sub(r"javascript:", "", cleaned, flags=re.IGNORECASE)
    # Remove on* event handlers (onclick, onload, etc.)
    cleaned = re.sub(r"on\w+\s*=", "", cleaned, flags=re.IGNORECASE)
    # Remove data: protocol for embedded content
    cleaned = re.sub(r"data:", "", cleaned, flags=re.IGNORECASE)

    return cleaned.strip()


# ─── Email Validation ──────────────────────────────────────────────────────

# Common disposable email domains (subset for workshop)
DISPOSABLE_DOMAINS = {
    "tempmail.com",
    "throwaway.email",
    "guerrillamail.com",
    "mailinator.com",
    "10minutemail.com",
    "trashmail.com",
    "yopmail.com",
}


def validate_email_domain(email: str) -> bool:
    """
    Check if an email uses a disposable/temporary domain.

    In a government context, disposable emails may not be
    acceptable for service request tracking.

    Args:
        email: Email address to validate.

    Returns:
        True if the domain is acceptable, False if disposable.
    """
    domain = email.split("@")[-1].lower()
    return domain not in DISPOSABLE_DOMAINS


# ─── JWT Authentication (Stubs) ────────────────────────────────────────────
#
# These are STUBS for workshop discussion. In production:
# - Use python-jose or PyJWT for token creation/verification
# - Store secrets in Azure Key Vault, not environment variables
# - Implement proper token refresh and revocation
# - Use HTTPS only for token transmission
# - Follow FedRAMP/CJIS requirements for authentication


def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a JWT access token (STUB).

    In production, this would:
    1. Encode the payload with a secret key
    2. Set an expiration time
    3. Sign with HS256 or RS256 algorithm
    4. Return the encoded token string

    Args:
        data: Payload data to encode in the token.
        expires_delta: Optional custom expiration time.

    Returns:
        A placeholder token string.
    """
    # WORKSHOP NOTE: This is a stub for discussion.
    # Real implementation would use python-jose:
    #
    # from jose import jwt
    # to_encode = data.copy()
    # expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=30))
    # to_encode.update({"exp": expire})
    # return jwt.encode(to_encode, SECRET_KEY, algorithm="HS256")

    return "stub-jwt-token-for-workshop-discussion"


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token (STUB).

    In production, this would:
    1. Decode the token with the secret key
    2. Validate the expiration
    3. Return the payload if valid
    4. Raise an exception if invalid

    Args:
        token: The JWT token string to verify.

    Returns:
        Decoded payload dict if valid, None otherwise.
    """
    # WORKSHOP NOTE: This is a stub for discussion.
    # Real implementation would use python-jose:
    #
    # from jose import jwt, JWTError
    # try:
    #     payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    #     return payload
    # except JWTError:
    #     return None

    if token == "stub-jwt-token-for-workshop-discussion":
        return {"sub": "workshop-user", "role": "admin"}
    return None


# ─── Rate Limiting (Pattern Example) ───────────────────────────────────────

class RateLimiter:
    """
    Simple in-memory rate limiter for API endpoints.

    WORKSHOP NOTE: This is for educational purposes.
    In production, use:
    - slowapi (https://github.com/laurentS/slowapi)
    - Redis-backed rate limiting for distributed systems
    - Azure API Management for enterprise rate limiting

    Usage:
        limiter = RateLimiter(max_requests=100, window_seconds=60)

        @app.middleware("http")
        async def rate_limit_middleware(request, call_next):
            client_ip = request.client.host
            if not limiter.is_allowed(client_ip):
                return JSONResponse(status_code=429, content={"detail": "Too many requests"})
            return await call_next(request)
    """

    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, client_id: str) -> bool:
        """
        Check if a client is within the rate limit.

        Args:
            client_id: Unique identifier for the client (e.g., IP address).

        Returns:
            True if the request is allowed, False if rate limited.
        """
        now = time.time()
        window_start = now - self.window_seconds

        # Remove old entries outside the window
        self._requests[client_id] = [
            t for t in self._requests[client_id] if t > window_start
        ]

        if len(self._requests[client_id]) >= self.max_requests:
            return False

        self._requests[client_id].append(now)
        return True

    def reset(self, client_id: str) -> None:
        """Reset the rate limit counter for a client."""
        self._requests.pop(client_id, None)
