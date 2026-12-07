"""
File Service – Handles saving, validating, and cleaning up uploaded files.
"""

import os
from fastapi import UploadFile, HTTPException
import aiofiles

from utils.file_utils import (
    validate_extension,
    validate_size,
    generate_temp_path,
    cleanup_file,
    ALLOWED_MIME_TYPES,
    MAX_FILE_SIZE_BYTES,
)


class FileService:
    """
    Manages the lifecycle of uploaded files:
    - Validate file type, MIME type, magic bytes, and size
    - Save to temp directory asynchronously
    - Provide cleanup after processing
    """

    async def save_upload(self, file: UploadFile) -> str:
        """
        Validate and save an uploaded file to a temp location.

        Args:
            file: FastAPI UploadFile object from the request.

        Returns:
            Absolute path to the saved temp file.

        Raises:
            HTTPException 400: If file type, MIME type, signature, or size is invalid.
            HTTPException 500: If the file cannot be saved.
        """
        # --- Validate extension ---
        filename = file.filename or ""
        if not validate_extension(filename):
            raise HTTPException(
                status_code=400,
                detail=(
                    f"File type not supported: '{filename}'. "
                    "Please upload a PDF, JPG, or PNG file."
                ),
            )

        # --- Validate MIME type if provided ---
        if file.content_type:
            content_type_clean = file.content_type.strip().lower()
            if content_type_clean not in ALLOWED_MIME_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"MIME type '{file.content_type}' is not allowed. "
                        f"Allowed types: {', '.join(sorted(ALLOWED_MIME_TYPES))}."
                    ),
                )

        # --- Read file content ---
        try:
            content = await file.read()
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to read uploaded file: {exc}",
            ) from exc

        # --- Validate magic bytes (file signature) ---
        ext_lower = filename.lower()
        if ext_lower.endswith(".pdf"):
            if not content.startswith(b"%PDF"):
                raise HTTPException(
                    status_code=400,
                    detail="File signature mismatch: expected a valid PDF document (%PDF signature missing).",
                )
        elif ext_lower.endswith((".jpg", ".jpeg")):
            if not content.startswith(b"\xff\xd8\xff"):
                raise HTTPException(
                    status_code=400,
                    detail="File signature mismatch: expected a valid JPEG image (FF D8 FF signature missing).",
                )
        elif ext_lower.endswith(".png"):
            if not content.startswith(b"\x89PNG"):
                raise HTTPException(
                    status_code=400,
                    detail="File signature mismatch: expected a valid PNG image (89 50 4E 47 signature missing).",
                )

        # --- Validate size ---
        if not validate_size(len(content)):
            max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
            raise HTTPException(
                status_code=400,
                detail=(
                    f"File size exceeds the {max_mb}MB limit. "
                    f"Your file is {len(content) / (1024 * 1024):.1f}MB. "
                    "Please compress the file and try again."
                ),
            )

        # --- Save to temp location ---
        temp_path = generate_temp_path(filename or "upload.pdf")
        try:
            async with aiofiles.open(temp_path, "wb") as f:
                await f.write(content)
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save uploaded file: {exc}",
            ) from exc

        return temp_path

    def delete_temp_file(self, file_path: str) -> None:
        """Remove a temp file after processing is complete."""
        cleanup_file(file_path)
