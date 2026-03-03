"""
City Service Request Tracker API.

A FastAPI application for managing city service requests.
Built as part of the AgentCon NYC GitHub Copilot Workshop.

EXERCISE: Use GitHub Copilot to complete the API endpoints below!
"""

import logging
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from src.models import (
    CategoryEnum,
    ServiceRequestCreate,
    ServiceRequestResponse,
    StatusEnum,
    StatusUpdate,
)
from src.crud import (
    create_request,
    get_request_by_id,
    get_all_requests,
    update_request_status,
    delete_request,
    count_requests_by_status,
)

# ─── App Configuration ──────────────────────────────────────────────────────

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="City Service Request Tracker",
    description="API for managing city service requests — AgentCon NYC Workshop",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Health Check ────────────────────────────────────────────────────────────

@app.get("/", tags=["health"])
async def health_check():
    """Health check endpoint — confirms the API is running."""
    return {
        "status": "healthy",
        "service": "City Service Request Tracker",
        "version": "1.0.0",
    }


# ─── Service Request Endpoints ──────────────────────────────────────────────

@app.post("/requests", response_model=ServiceRequestResponse, status_code=201, tags=["requests"])
async def api_create_request(request: ServiceRequestCreate):
    """
    Create a new service request.

    Accepts citizen-submitted service requests (potholes, streetlights, etc.)
    and stores them in the database.
    """
    # TODO: Use Copilot to implement this endpoint
    # Hint: Call create_request() from crud.py
    # Handle potential errors with try/except
    # Return the created request with 201 status
    pass


@app.get("/requests/{request_id}", response_model=ServiceRequestResponse, tags=["requests"])
async def api_get_request(request_id: int):
    """
    Retrieve a service request by ID.

    Returns the full details of a specific service request.
    """
    # TODO: Use Copilot to implement this endpoint
    # Hint: Call get_request_by_id() and handle the case where it returns None
    # Raise HTTPException(status_code=404) if not found
    pass


@app.get("/requests", response_model=list[ServiceRequestResponse], tags=["requests"])
async def api_list_requests(
    status: Optional[StatusEnum] = Query(None, description="Filter by status"),
    category: Optional[CategoryEnum] = Query(None, description="Filter by category"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum records to return"),
):
    """
    List all service requests with optional filtering and pagination.

    Supports filtering by status and category, with pagination controls.
    """
    # TODO: Use Copilot to implement this endpoint
    # Hint: Call get_all_requests() with the filter parameters
    # Convert enum values to strings if they're not None
    pass


@app.patch("/requests/{request_id}/status", response_model=ServiceRequestResponse, tags=["requests"])
async def api_update_status(request_id: int, status_update: StatusUpdate):
    """
    Update the status of a service request.

    Used to track progress: pending → in_progress → resolved → closed.
    """
    # TODO: Use Copilot to implement this endpoint
    # Hint: Call update_request_status() and handle None return (404)
    pass


@app.delete("/requests/{request_id}", status_code=204, tags=["requests"])
async def api_delete_request(request_id: int):
    """
    Delete a service request.

    Permanently removes a service request from the system.
    """
    # TODO: Use Copilot to implement this endpoint
    # Hint: Call delete_request() and handle False return (404)
    pass


@app.get("/requests/stats/summary", tags=["analytics"])
async def api_request_stats():
    """
    Get service request statistics grouped by status.

    Returns counts of requests in each status for dashboard analytics.
    """
    # TODO: Use Copilot to implement this endpoint
    # Hint: Call count_requests_by_status()
    pass


# ─── Bonus: Azure OpenAI Integration ────────────────────────────────────────
# Exercise 4: Add a POST /summarize endpoint here
# See docs/exercises/04_bonus_azure_openai.md for instructions
