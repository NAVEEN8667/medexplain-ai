"""
Upload route – POST /api/upload
Validates and saves an uploaded medical report file.
"""

import os
from fastapi import APIRouter, UploadFile, File, Request
from pydantic import BaseModel

from services.file_service import FileService
from utils.rate_limiter import limiter

router = APIRouter()
file_service = FileService()


class UploadResponse(BaseModel):
    success: bool
    message: str
    file_path: str
    filename: str
    file_size_kb: float


@router.post("/upload", response_model=UploadResponse)
async def upload_file(request: Request, file: UploadFile = File(...)):
    """
    Accept a medical report file (PDF / JPG / PNG),
    validate it, save it to a temp location, and return
    the temp path for subsequent analysis.

    Args:
        request: FastAPI Request for rate limiting.
        file: The uploaded file from the multipart form.

    Returns:
        Upload response with temp file path for use in /analyze.
    """
    limiter.check(request)

    temp_path = await file_service.save_upload(file)
    file_size_kb = os.path.getsize(temp_path) / 1024

    return UploadResponse(
        success=True,
        message="File uploaded successfully. Ready for analysis.",
        file_path=temp_path,
        filename=file.filename or "unknown",
        file_size_kb=round(file_size_kb, 2),
    )
