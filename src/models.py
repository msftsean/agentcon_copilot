"""
Pydantic models for the City Service Request Tracker.

These models define the data schema for service requests,
providing automatic validation and serialization.
"""

import re
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# ─── Enums ───────────────────────────────────────────────────────────────────

class StatusEnum(str, Enum):
    """Valid statuses for a service request."""
    pending = "pending"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"


class PriorityEnum(str, Enum):
    """Priority levels for service requests."""
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class CategoryEnum(str, Enum):
    """Categories of city service requests."""
    roads = "roads"
    utilities = "utilities"
    parks = "parks"
    sanitation = "sanitation"
    other = "other"


# ─── Request Models ─────────────────────────────────────────────────────────

class ServiceRequestCreate(BaseModel):
    """Schema for creating a new service request."""

    title: str = Field(..., min_length=3, max_length=200, description="Brief title of the request")
    description: str = Field(..., min_length=10, max_length=2000, description="Detailed description")
    category: CategoryEnum = Field(..., description="Service category")
    priority: PriorityEnum = Field(default=PriorityEnum.medium, description="Priority level")
    citizen_name: str = Field(..., min_length=2, max_length=100, description="Name of the citizen")
    citizen_email: EmailStr = Field(..., description="Contact email")
    address: str = Field(..., min_length=5, max_length=300, description="Location/address")
    phone: Optional[str] = Field(None, max_length=20, description="Contact phone number")

    @field_validator("title", "description", "citizen_name", "address")
    @classmethod
    def sanitize_input(cls, v: str) -> str:
        """Remove potentially dangerous HTML/script content (XSS prevention)."""
        # Strip HTML tags
        cleaned = re.sub(r"<[^>]*>", "", v)
        # Remove javascript: protocols
        cleaned = re.sub(r"javascript:", "", cleaned, flags=re.IGNORECASE)
        # Remove on* event handlers
        cleaned = re.sub(r"on\w+\s*=", "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone number format."""
        if v is None:
            return v
        # Allow digits, spaces, dashes, parentheses, plus sign
        cleaned = re.sub(r"[^\d\s\-\(\)\+]", "", v)
        digits = re.sub(r"\D", "", cleaned)
        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("Phone number must have between 7 and 15 digits")
        return cleaned


class ServiceRequestResponse(BaseModel):
    """Schema for service request responses (read operations)."""

    id: int
    title: str
    description: str
    category: str
    status: str
    priority: str
    citizen_name: str
    citizen_email: str
    address: str
    phone: Optional[str] = None
    created_at: str
    updated_at: Optional[str] = None
    resolved_at: Optional[str] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class ServiceRequestUpdate(BaseModel):
    """Schema for partial updates to a service request."""

    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, min_length=10, max_length=2000)
    category: Optional[CategoryEnum] = None
    priority: Optional[PriorityEnum] = None
    assigned_to: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = Field(None, max_length=2000)


class StatusUpdate(BaseModel):
    """Schema for updating the status of a service request."""

    status: StatusEnum = Field(..., description="New status value")
    notes: Optional[str] = Field(None, max_length=500, description="Optional status change notes")
