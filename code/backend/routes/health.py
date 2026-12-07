"""
Health check route – GET /api/health
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    message: str
    version: str


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Returns the API health status.
    Used by the frontend and monitoring tools.
    """
    return HealthResponse(
        status="ok",
        message="MedExplain AI API is running",
        version="1.0.0",
    )
