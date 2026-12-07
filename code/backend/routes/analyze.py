"""
Analyze route – POST /api/analyze
Runs the full agent pipeline on a previously uploaded report.
"""

import os
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Any

from agents.response_agent import ResponseAgent
from services.file_service import FileService
from utils.file_utils import get_temp_dir, is_temp_upload_path, validate_extension
from utils.rate_limiter import limiter

router = APIRouter()
file_service = FileService()


class AnalyzeRequest(BaseModel):
    file_path: str
    filename: str
    language: str = "English"   # Regional language for the AI response


class AnalyzeResponse(BaseModel):
    success: bool
    data: dict[str, Any]
    language: str


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_report(request: Request, body: AnalyzeRequest):
    """
    Run the full AI agent pipeline on an uploaded medical report.

    Expects:
        body.file_path: Temp file path returned from /api/upload
        body.filename:  Original filename (used to determine PDF vs image)
        body.language:  Language for the AI response (default: "English")
                   Supported: English, Hindi, Tamil, Telugu, Kannada, Malayalam,
                               Bengali, Marathi, Gujarati, Punjabi

    Returns:
        Structured JSON explanation of the medical report in the chosen language.
    """
    limiter.check(request)

    # Resolve real path and prevent path traversal outside temp directory
    real_temp_dir = os.path.realpath(get_temp_dir())
    try:
        real_file_path = os.path.realpath(body.file_path)
        common = os.path.commonpath([real_temp_dir, real_file_path])
    except (ValueError, OSError):
        raise HTTPException(
            status_code=400,
            detail="The analysis request must reference a valid uploaded file.",
        )

    if (
        common != real_temp_dir
        or real_file_path == real_temp_dir
        or not is_temp_upload_path(real_file_path)
        or not validate_extension(body.filename)
    ):
        raise HTTPException(
            status_code=400,
            detail="The analysis request must reference a valid uploaded file.",
        )

    # Verify the validated upload still exists.
    if not os.path.isfile(real_file_path):
        raise HTTPException(
            status_code=404,
            detail="Uploaded file not found. Please upload the file again.",
        )

    try:
        agent = ResponseAgent()
        result = await agent.process(
            file_path=real_file_path,
            filename=body.filename,
            language=body.language,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        # Always clean up the temp file after processing
        file_service.delete_temp_file(real_file_path)

    return AnalyzeResponse(success=True, data=result, language=body.language)
