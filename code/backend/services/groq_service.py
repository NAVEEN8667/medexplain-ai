"""
Groq Service – Fallback AI client using Groq-hosted models.

Used when Gemini is unavailable or hits rate limits.
  - Primary fallback:  qwen/qwen3.8-27b   (analysis / vision)
  - Secondary fallback: openai/gpt-oss-120b (reasoning heavy tasks)
"""

import os
import json
from typing import Any

from prompts.medical_prompt import build_analysis_prompt
from utils.json_utils import extract_json_from_text


class GroqService:
    """
    Fallback AI client powered by Groq's ultra-fast inference.

    Models used:
      - qwen/qwen3.8-27b     → main report analysis (+ vision for OCR fallback)
      - openai/gpt-oss-120b  → reasoning-intensive fallback
    """

    ANALYSIS_MODEL = os.getenv("GROQ_ANALYSIS_MODEL", "qwen/qwen3.8-27b")
    REASONING_MODEL = os.getenv("GROQ_REASONING_MODEL", "openai/gpt-oss-120b")

    def __init__(self):
        try:
            from groq import Groq  # type: ignore
            self._Groq = Groq
        except ImportError:
            raise RuntimeError(
                "groq package is not installed. Run: pip install groq"
            )

        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if not api_key or api_key == "your_groq_api_key_here":
            raise RuntimeError(
                "GROQ_API_KEY is not set. "
                "Please add your Groq API key to backend/.env as GROQ_API_KEY=..."
            )
        self.client = self._Groq(api_key=api_key)

    def _stream_to_text(self, completion) -> str:
        """Collect streamed chunks into a single string."""
        parts: list[str] = []
        for chunk in completion:
            delta = chunk.choices[0].delta.content
            if delta:
                parts.append(delta)
        return "".join(parts)

    async def analyse_report(
        self,
        report_text: str,
        context_hint: str = "",
        language: str = "English",
        retry_instruction: str = "",
    ) -> dict[str, Any]:
        """
        Analyse a medical report using qwen/qwen3.8-27b.

        Args:
            report_text:       Cleaned text from the uploaded report.
            context_hint:      Optional entity context from the medical entity agent.
            language:          Language for the AI response (e.g. "Tamil", "Hindi").
            retry_instruction: Optional instruction if retrying after grounding check failure.

        Returns:
            Parsed JSON dictionary with structured report explanation.

        Raises:
            RuntimeError: If Groq API call fails.
            ValueError:   If response cannot be parsed as JSON.
        """
        enriched_text = f"{context_hint}\n\n{report_text}" if context_hint else report_text
        full_prompt = build_analysis_prompt(
            enriched_text,
            language=language,
            retry_instruction=retry_instruction,
        )

        try:
            completion = self.client.chat.completions.create(
                model=self.ANALYSIS_MODEL,
                messages=[{"role": "user", "content": full_prompt}],
                temperature=0.6,
                max_completion_tokens=4096,
                top_p=0.95,
                reasoning_effort="default",
                stream=True,
                stop=None,
            )
            raw_text = self._stream_to_text(completion)

            if not raw_text.strip():
                raise RuntimeError("Groq (qwen3.6-27b) returned an empty response.")

            return extract_json_from_text(raw_text)

        except ValueError as exc:
            raise ValueError(f"Failed to parse Groq (qwen3.6-27b) response as JSON: {exc}") from exc
        except Exception as exc:
            raise RuntimeError(f"Groq (qwen3.6-27b) API error: {exc}") from exc

    async def reasoning_fallback(
        self,
        report_text: str,
        context_hint: str = "",
        language: str = "English",
        retry_instruction: str = "",
    ) -> dict[str, Any]:
        """
        Secondary reasoning fallback using openai/gpt-oss-120b via Groq.
        Used when the primary Groq model also fails.

        Args:
            report_text:       Cleaned text from the uploaded report.
            context_hint:      Optional entity context.
            language:          Language for the AI response.
            retry_instruction: Optional instruction if retrying after grounding check failure.

        Returns:
            Parsed JSON dictionary with structured report explanation.

        Raises:
            RuntimeError: If Groq reasoning API call fails.
        """
        enriched_text = f"{context_hint}\n\n{report_text}" if context_hint else report_text
        full_prompt = build_analysis_prompt(
            enriched_text,
            language=language,
            retry_instruction=retry_instruction,
        )

        try:
            completion = self.client.chat.completions.create(
                model=self.REASONING_MODEL,
                messages=[{"role": "user", "content": full_prompt}],
                temperature=1,
                max_completion_tokens=4096,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
                stop=None,
            )
            raw_text = self._stream_to_text(completion)

            if not raw_text.strip():
                raise RuntimeError("Groq (gpt-oss-120b) returned an empty response.")

            return extract_json_from_text(raw_text)

        except ValueError as exc:
            raise ValueError(f"Failed to parse Groq (gpt-oss-120b) response as JSON: {exc}") from exc
        except Exception as exc:
            raise RuntimeError(f"Groq (gpt-oss-120b) API error: {exc}") from exc

    def ocr_vision_extract(self, image_path: str) -> str:
        """
        Use qwen/qwen3.6-27b vision to extract text from an image.
        Acts as a fallback OCR when EasyOCR fails or returns insufficient text.

        Args:
            image_path: Absolute path to a PNG/JPG image.

        Returns:
            Extracted text string.

        Raises:
            RuntimeError: If Groq vision call fails.
        """
        import base64
        from pathlib import Path

        try:
            img_bytes = Path(image_path).read_bytes()
            b64_img = base64.b64encode(img_bytes).decode("utf-8")

            # Determine MIME type
            suffix = Path(image_path).suffix.lower()
            mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"

            completion = self.client.chat.completions.create(
                model=self.ANALYSIS_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime};base64,{b64_img}"
                                },
                            },
                            {
                                "type": "text",
                                "text": (
                                    "Extract ALL text from this medical document image exactly as it appears. "
                                    "Include every number, unit, label, and value. Do not interpret, only transcribe."
                                ),
                            },
                        ],
                    }
                ],
                temperature=0.1,
                max_completion_tokens=2048,
                top_p=0.95,
                stream=True,
                stop=None,
            )
            return self._stream_to_text(completion).strip()

        except Exception as exc:
            raise RuntimeError(f"Groq vision OCR failed for '{image_path}': {exc}") from exc
