"""
Gemini Service – Handles all communication with Google Gemini 2.5 Flash API.
Falls back to Groq (qwen3.6-27b → gpt-oss-120b) when Gemini is unavailable or rate-limited.
"""

import os
import logging
from typing import Any

from google import genai
from google.genai import types

from prompts.medical_prompt import build_analysis_prompt
from utils.json_utils import extract_json_from_text

logger = logging.getLogger(__name__)


class GeminiService:
    """
    Primary AI client: Google Gemini 2.5 Flash.
    Falls back automatically to Groq when Gemini fails.
    """

    MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    # Error signals that indicate a rate-limit or quota error from Gemini
    RATE_LIMIT_SIGNALS = (
        "429",
        "resource_exhausted",
        "quota",
        "rate limit",
        "rate_limit",
        "too many requests",
    )

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. "
                "Please add your Gemini API key to the backend/.env file."
            )
        # Google AI Studio keys use either AIza... (old) or AQ... (new) prefix
        self.client = genai.Client(api_key=api_key)
        self._groq: Any = None  # Lazy-loaded fallback

    def _get_groq(self):
        """Lazy-load the Groq service only when a fallback is needed."""
        if self._groq is None:
            try:
                from services.groq_service import GroqService
                self._groq = GroqService()
            except RuntimeError as exc:
                logger.warning("Groq fallback unavailable: %s", exc)
                self._groq = False  # Mark as unavailable so we don't retry
        return self._groq if self._groq else None

    def _is_rate_limit_error(self, error: Exception) -> bool:
        """Return True if the exception looks like a Gemini quota / rate-limit error."""
        msg = str(error).lower()
        return any(signal in msg for signal in self.RATE_LIMIT_SIGNALS)

    async def analyse_report(
        self,
        report_text: str,
        context_hint: str = "",
        language: str = "English",
        retry_instruction: str = "",
    ) -> dict[str, Any]:
        """
        Send the medical report text to Gemini and return parsed JSON.
        Falls back to Groq if Gemini hits a rate limit or any error occurs.

        Args:
            report_text:       Cleaned, extracted text from the medical report.
            context_hint:      Optional context string from the medical entity agent.
            language:          Language for the AI response (e.g. "Tamil", "Hindi").
            retry_instruction: Optional instruction if retrying after grounding check failure.

        Returns:
            Parsed JSON dictionary with the structured report explanation.

        Raises:
            RuntimeError: If all AI providers fail.
            ValueError:   If the response cannot be parsed as JSON.
        """
        enriched_text = f"{context_hint}\n\n{report_text}" if context_hint else report_text
        full_prompt = build_analysis_prompt(
            enriched_text,
            language=language,
            retry_instruction=retry_instruction,
        )

        # ── Attempt 1: Gemini ────────────────────────────────────────────────
        try:
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    topP=0.95,
                    maxOutputTokens=8192,
                    responseMimeType="application/json",
                ),
            )

            if not response or not response.text:
                raise RuntimeError("Gemini returned an empty response.")

            return extract_json_from_text(response.text)

        except (ValueError, RuntimeError) as gemini_exc:
            # Re-raise JSON parse errors directly (not a quota issue)
            if not self._is_rate_limit_error(gemini_exc):
                logger.warning(
                    "Gemini failed (non-quota error: %s), attempting Groq fallback...",
                    gemini_exc,
                )
            else:
                logger.warning(
                    "Gemini rate-limited, switching to Groq fallback..."
                )

        except Exception as gemini_exc:
            logger.warning(
                "Gemini API error: %s – attempting Groq fallback...", gemini_exc
            )

        # ── Attempt 2: Groq qwen3.6-27b ─────────────────────────────────────
        groq = self._get_groq()
        if groq:
            try:
                logger.info("Groq fallback: using qwen/qwen3.6-27b ...")
                return await groq.analyse_report(
                    report_text=report_text,
                    context_hint=context_hint,
                    language=language,
                    retry_instruction=retry_instruction,
                )
            except Exception as groq_exc:
                logger.warning(
                    "Groq (qwen3.6-27b) failed: %s – trying reasoning fallback...",
                    groq_exc,
                )

            # ── Attempt 3: Groq gpt-oss-120b reasoning ──────────────────────
            try:
                logger.info("Groq reasoning fallback: using openai/gpt-oss-120b ...")
                return await groq.reasoning_fallback(
                    report_text=report_text,
                    context_hint=context_hint,
                    language=language,
                    retry_instruction=retry_instruction,
                )
            except Exception as reasoning_exc:
                raise RuntimeError(
                    f"All AI providers failed. "
                    f"Groq reasoning error: {reasoning_exc}"
                ) from reasoning_exc

        raise RuntimeError(
            "Gemini API failed and Groq fallback is not configured. "
            "Please set GROQ_API_KEY in backend/.env."
        )
