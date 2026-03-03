"""
City Service Request Tracker API.
SOLUTION FILE — Complete implementation with all endpoints working.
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

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="City Service Request Tracker",
    description="API for managing city service requests — AgentCon NYC Workshop",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "City Service Request Tracker",
        "version": "1.0.0",
    }


@app.post("/requests", response_model=ServiceRequestResponse, status_code=201, tags=["requests"])
async def api_create_request(request: ServiceRequestCreate):
    """Create a new service request."""
    try:
        result = create_request(request)
        if result is None:
            raise HTTPException(status_code=500, detail="Failed to create request")
        logger.info(f"Created service request with ID: {result['id']}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating request: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/requests/{request_id}", response_model=ServiceRequestResponse, tags=["requests"])
async def api_get_request(request_id: int):
    """Retrieve a service request by ID."""
    result = get_request_by_id(request_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Request {request_id} not found")
    return result


@app.get("/requests", response_model=list[ServiceRequestResponse], tags=["requests"])
async def api_list_requests(
    status: Optional[StatusEnum] = Query(None, description="Filter by status"),
    category: Optional[CategoryEnum] = Query(None, description="Filter by category"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum records to return"),
):
    """List all service requests with optional filtering and pagination."""
    status_value = status.value if status else None
    category_value = category.value if category else None
    return get_all_requests(
        status=status_value,
        category=category_value,
        skip=skip,
        limit=limit,
    )


@app.patch("/requests/{request_id}/status", response_model=ServiceRequestResponse, tags=["requests"])
async def api_update_status(request_id: int, status_update: StatusUpdate):
    """Update the status of a service request."""
    result = update_request_status(request_id, status_update)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Request {request_id} not found")
    logger.info(f"Updated request {request_id} status to {status_update.status.value}")
    return result


@app.delete("/requests/{request_id}", status_code=204, tags=["requests"])
async def api_delete_request(request_id: int):
    """Delete a service request."""
    deleted = delete_request(request_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Request {request_id} not found")
    logger.info(f"Deleted request {request_id}")
    return None


@app.get("/requests/stats/summary", tags=["analytics"])
async def api_request_stats():
    """Get service request statistics grouped by status."""
    try:
        stats = count_requests_by_status()
        total = sum(stats.values())
        return {
            "total_requests": total,
            "by_status": stats,
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
