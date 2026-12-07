"""
File utility helpers – MIME type validation, size checks, temp path generation.
"""

import os
import uuid
import mimetypes
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ALLOWED_MIME_TYPES: set[str] = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/jpg",
}

ALLOWED_EXTENSIONS: set[str] = {".pdf", ".jpg", ".jpeg", ".png"}

MAX_FILE_SIZE_BYTES: int = int(os.getenv("MAX_FILE_SIZE_MB", "20")) * 1024 * 1024


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def validate_extension(filename: str) -> bool:
    """Return True if the file extension is allowed."""
    ext = Path(filename).suffix.lower()
    return ext in ALLOWED_EXTENSIONS


def validate_size(file_size: int) -> bool:
    """Return True if file size is within the allowed limit."""
    return file_size <= MAX_FILE_SIZE_BYTES


def is_pdf(filename: str) -> bool:
    """Return True if the file is a PDF based on extension."""
    return Path(filename).suffix.lower() == ".pdf"


def is_image(filename: str) -> bool:
    """Return True if the file is an image (JPG or PNG)."""
    return Path(filename).suffix.lower() in {".jpg", ".jpeg", ".png"}


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------

def get_temp_dir() -> str:
    """Return the configured temp directory path, creating it if necessary."""
    temp_dir = os.getenv("TEMP_DIR", "./temp_uploads")
    os.makedirs(temp_dir, exist_ok=True)
    return temp_dir


def generate_temp_path(filename: str) -> str:
    """
    Generate a unique temp file path to avoid collisions.

    Args:
        filename: Original uploaded filename.

    Returns:
        Absolute path to a unique temp file location.
    """
    ext = Path(filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    return os.path.join(get_temp_dir(), unique_name)


def is_temp_upload_path(file_path: str) -> bool:
    """Return True only when ``file_path`` resolves inside the upload directory."""
    try:
        upload_root = Path(get_temp_dir()).resolve()
        candidate = Path(file_path).resolve(strict=False)
        return os.path.commonpath((str(upload_root), str(candidate))) == str(upload_root)
    except (OSError, ValueError, TypeError):
        return False


import logging

logger = logging.getLogger(__name__)


def cleanup_file(file_path: str) -> None:
    """Remove a temp file if it exists, logging warnings on failure."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except OSError as exc:
        logger.warning("Failed to clean up temp file '%s': %s", file_path, exc)
