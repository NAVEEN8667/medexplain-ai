"""
Simplification Agent – Prepares and cleans extracted text before
sending to Gemini for AI-powered simplification.
"""

import re


class SimplificationAgent:
    """
    Pre-processes raw extracted text to improve quality before
    sending to the LLM. Removes noise, normalises whitespace,
    and truncates to a safe token limit.
    """

    MAX_CHARS = 12_000  # ~3000 tokens – safe limit for Gemini context

    def clean(self, raw_text: str) -> str:
        """
        Clean and normalise extracted report text.

        Steps:
        - Remove non-printable characters
        - Normalise multiple spaces/newlines
        - Remove page number artifacts
        - Truncate if over the token limit

        Args:
            raw_text: Raw text from ParserAgent or OCRAgent.

        Returns:
            Cleaned, normalised text ready for the AI prompt.
        """
        if not raw_text:
            return ""

        # Remove null bytes and non-printable characters (keep newlines, tabs)
        text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\x80-\xFF]", " ", raw_text)

        # Remove standalone page numbers (e.g., "1", "Page 1 of 5")
        text = re.sub(r"(?i)\bpage\s+\d+\s*(of\s*\d+)?\b", "", text)

        # Collapse runs of 3+ newlines to double newline
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Collapse multiple spaces into one
        text = re.sub(r" {2,}", " ", text)

        # Strip each line
        lines = [line.strip() for line in text.split("\n")]
        text = "\n".join(lines).strip()

        # Truncate if too long (keep the first MAX_CHARS characters)
        if len(text) > self.MAX_CHARS:
            text = text[: self.MAX_CHARS]
            text += "\n\n[Report truncated to fit analysis limits.]"

        return text

    def is_meaningful(self, text: str) -> bool:
        """
        Return True if the text has enough content to analyse.
        Guards against empty or near-empty extractions.

        Args:
            text: Cleaned text.

        Returns:
            True if text has sufficient content.
        """
        # At least 30 meaningful words
        words = [w for w in text.split() if len(w) > 2]
        return len(words) >= 30
