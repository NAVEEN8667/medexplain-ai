"""
OCR Agent – Extracts text from scanned PDFs and images using EasyOCR.
Falls back gracefully if EasyOCR is unavailable.
"""

import io
import os
import sys
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

import fitz  # PyMuPDF – used to convert PDF pages to images for OCR


class OCRAgent:
    """
    Uses EasyOCR to extract text from:
    - Image files (JPG, PNG)
    - Scanned / image-based PDF files (converted to images first)
    """

    def __init__(self):
        self._reader = None  # Lazy-load to avoid startup delay

    def _get_reader(self):
        """
        Lazy-initialise EasyOCR reader (downloads model on first use).
        Wraps stdout/stderr in UTF-8 on Windows to prevent charmap errors
        caused by EasyOCR's Unicode progress bar characters (e.g. '█').
        """
        if self._reader is None:
            try:
                import easyocr  # type: ignore

                # ── Fix: force UTF-8 on Windows console streams ──────────
                # We create temporary TextIOWrapper objects around the underlying
                # buffers.  IMPORTANT: we must call .detach() before restoring
                # the originals so the wrapper releases the buffer without
                # closing it (otherwise the original stream becomes unusable).
                _orig_stdout = sys.stdout
                _orig_stderr = sys.stderr
                _tmp_stdout = None
                _tmp_stderr = None
                try:
                    if hasattr(sys.stdout, "buffer"):
                        _tmp_stdout = io.TextIOWrapper(
                            sys.stdout.buffer, encoding="utf-8", errors="replace"
                        )
                        sys.stdout = _tmp_stdout
                    if hasattr(sys.stderr, "buffer"):
                        _tmp_stderr = io.TextIOWrapper(
                            sys.stderr.buffer, encoding="utf-8", errors="replace"
                        )
                        sys.stderr = _tmp_stderr
                    # verbose=False suppresses the EasyOCR progress bar entirely
                    self._reader = easyocr.Reader(["en"], gpu=False, verbose=False)
                finally:
                    # Detach first so the wrappers don't close the shared buffer
                    if _tmp_stdout is not None:
                        _tmp_stdout.detach()
                    if _tmp_stderr is not None:
                        _tmp_stderr.detach()
                    sys.stdout = _orig_stdout
                    sys.stderr = _orig_stderr
                # ─────────────────────────────────────────────────────────────

            except ImportError:
                raise RuntimeError(
                    "EasyOCR is not installed. Run: pip install easyocr"
                )
        return self._reader

    def extract_from_image(self, image_path: str) -> str:
        """
        Run OCR on a single image file.

        Args:
            image_path: Absolute path to a JPG or PNG file.

        Returns:
            Extracted text as a single string.
        """
        try:
            reader = self._get_reader()

            # ── Fix: force UTF-8 on Windows console streams during inference ──
            # EasyOCR emits Unicode block characters (e.g. '█') in its progress
            # output both at load time *and* at readtext() time.  The charmap
            # codec used by the default Windows console cannot encode them, so
            # we wrap stdout/stderr in a UTF-8 TextIOWrapper for the duration.
            # Call .detach() before restoring to avoid closing the shared buffer.
            _orig_stdout = sys.stdout
            _orig_stderr = sys.stderr
            _tmp_stdout = None
            _tmp_stderr = None
            try:
                if hasattr(sys.stdout, "buffer"):
                    _tmp_stdout = io.TextIOWrapper(
                        sys.stdout.buffer, encoding="utf-8", errors="replace"
                    )
                    sys.stdout = _tmp_stdout
                if hasattr(sys.stderr, "buffer"):
                    _tmp_stderr = io.TextIOWrapper(
                        sys.stderr.buffer, encoding="utf-8", errors="replace"
                    )
                    sys.stderr = _tmp_stderr
                results = reader.readtext(image_path, detail=0, paragraph=True)
            finally:
                if _tmp_stdout is not None:
                    _tmp_stdout.detach()
                if _tmp_stderr is not None:
                    _tmp_stderr.detach()
                sys.stdout = _orig_stdout
                sys.stderr = _orig_stderr
            # ─────────────────────────────────────────────────────────────────

            return "\n".join(results).strip()
        except Exception as exc:
            raise RuntimeError(
                f"OCRAgent failed to read image '{image_path}': {exc}"
            ) from exc

    def extract_from_pdf(self, pdf_path: str) -> str:
        """
        Convert each PDF page to an image, then run OCR on each.
        Used when the PDF has no embedded text layer (scanned documents).

        Args:
            pdf_path: Absolute path to the PDF file.

        Returns:
            Concatenated OCR text from all pages.
        """
        try:
            doc = fitz.open(pdf_path)
            temp_dir = os.path.join(os.path.dirname(pdf_path), "_ocr_tmp")
            os.makedirs(temp_dir, exist_ok=True)

            all_text: list[str] = []

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                # Render page at 2x zoom for better OCR accuracy
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)  # type: ignore[attr-defined]
                img_path = os.path.join(temp_dir, f"page_{page_num + 1}.png")
                pix.save(img_path)

                page_text = self.extract_from_image(img_path)
                if page_text:
                    all_text.append(f"--- Page {page_num + 1} ---\n{page_text}")

                # Clean up temp image
                try:
                    os.remove(img_path)
                except OSError as exc:
                    logger.warning("Failed to remove OCR temp image '%s': %s", img_path, exc)

            doc.close()

            # Remove temp dir if empty
            try:
                os.rmdir(temp_dir)
            except OSError as exc:
                logger.warning("Failed to remove OCR temp directory '%s': %s", temp_dir, exc)

            return "\n\n".join(all_text).strip()

        except Exception as exc:
            raise RuntimeError(
                f"OCRAgent failed to process PDF '{pdf_path}': {exc}"
            ) from exc
