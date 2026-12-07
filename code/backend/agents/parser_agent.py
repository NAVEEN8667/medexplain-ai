"""
Parser Agent – Extracts text from PDF files using PyMuPDF (fitz).
"""

import fitz  # PyMuPDF


class ParserAgent:
    """
    Responsible for extracting raw text content from PDF documents.
    Uses PyMuPDF for reliable text layer extraction.
    """

    def extract_text(self, file_path: str) -> str:
        """
        Extract all text from a PDF file, page by page.

        Args:
            file_path: Absolute path to the PDF file.

        Returns:
            Concatenated text from all pages, stripped of excess whitespace.

        Raises:
            RuntimeError: If the file cannot be opened or parsed.
        """
        try:
            doc = fitz.open(file_path)
            pages_text: list[str] = []

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text("text")  # type: ignore[attr-defined]
                if text.strip():
                    pages_text.append(f"--- Page {page_num + 1} ---\n{text.strip()}")

            doc.close()
            full_text = "\n\n".join(pages_text).strip()

            if not full_text:
                return ""  # Signal to caller that OCR fallback is needed

            return full_text

        except Exception as exc:
            raise RuntimeError(
                f"ParserAgent failed to extract text from PDF: {exc}"
            ) from exc

    def is_scanned_pdf(self, file_path: str) -> bool:
        """
        Heuristic: If a PDF has no extractable text (or very little),
        it is likely a scanned image-based PDF and needs OCR.

        Args:
            file_path: Absolute path to the PDF file.

        Returns:
            True if the PDF appears to be scanned (requires OCR).
        """
        try:
            text = self.extract_text(file_path)
            # Threshold: fewer than 50 meaningful characters = scanned
            return len(text.strip()) < 50
        except RuntimeError:
            return True  # If parsing fails, assume scanned
