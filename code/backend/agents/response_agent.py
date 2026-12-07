"""
Response Agent – Orchestrates all agents in the correct order and
returns the final structured JSON response to the API route.
"""

import logging
from typing import Any

from agents.parser_agent import ParserAgent
from agents.ocr_agent import OCRAgent
from agents.medical_entity_agent import MedicalEntityAgent
from agents.simplification_agent import SimplificationAgent
from agents.safety_agent import SafetyAgent
from services.gemini_service import GeminiService
from services.range_validator import validate_test_results
from utils.file_utils import is_pdf, is_image
from utils.json_utils import validate_report_json

logger = logging.getLogger(__name__)


class ResponseAgent:
    """
    Coordinates the full agent pipeline:
    Parser/OCR → Entity Detection → Simplification → Gemini AI → Safety → Response
    """

    def __init__(self):
        self.parser = ParserAgent()
        self.ocr = OCRAgent()
        self.entity_agent = MedicalEntityAgent()
        self.simplification = SimplificationAgent()
        self.safety = SafetyAgent()
        self.gemini = GeminiService()

    async def process(
        self,
        file_path: str,
        filename: str,
        language: str = "English",
    ) -> dict[str, Any]:
        """
        Run the full agent pipeline on an uploaded medical report.

        Args:
            file_path: Absolute path to the saved temp file.
            filename:  Original filename (used to determine file type).
            language:  Language in which AI should return the explanation
                       (e.g. "Tamil", "Hindi", "Telugu"). Defaults to "English".

        Returns:
            Validated, structured JSON report data.

        Raises:
            ValueError:  If the file cannot be processed or text is insufficient.
            RuntimeError: If AI analysis fails.
        """

        # ── Step 1: Extract text ─────────────────────────────────────────
        raw_text = ""

        if is_pdf(filename):
            # Try native PDF text extraction first
            raw_text = self.parser.extract_text(file_path)
            is_scanned = self.parser.is_scanned_pdf(file_path) or not raw_text

            if is_scanned:
                # Fallback to OCR for scanned/image-based PDFs
                raw_text = self.ocr.extract_from_pdf(file_path)

        elif is_image(filename):
            # Direct OCR for image files
            raw_text = self.ocr.extract_from_image(file_path)

        else:
            raise ValueError(f"Unsupported file type: {filename}")

        # ── Step 2: Simplification – clean the raw text ──────────────────
        cleaned_text = self.simplification.clean(raw_text)

        # ── Step 3: Safety check – ensure sufficient content ─────────────
        is_sufficient, error_msg = self.safety.is_text_sufficient(cleaned_text)
        if not is_sufficient:
            raise ValueError(error_msg)

        # ── Step 4: Entity detection – enrich prompt context ─────────────
        entities = self.entity_agent.analyse(cleaned_text)
        context_hint = self.entity_agent.enrich_prompt_context(entities)

        # ── Step 5: Gemini AI analysis (with at most 1 retry on unsupported diagnosis) ───
        retry_count = 0
        retry_instruction = ""
        safe_response: dict[str, Any] = {}

        for attempt in range(2):
            raw_json = await self.gemini.analyse_report(
                report_text=cleaned_text,
                context_hint=context_hint,
                language=language,
                retry_instruction=retry_instruction,
            )

            # ── Step 6: Validate JSON structure ──────────────────────────────
            validated = validate_report_json(raw_json)

            # ── Step 6b: Rule-based range validation ─────────────────────────
            validated = validate_test_results(validated, language=language)

            # ── Step 7: Safety validation and grounding check on AI output ───
            safe_response = self.safety.validate(validated, cleaned_text)

            unsupported = [
                f for f in safe_response.get("safety_flags", [])
                if f.get("type") == "unsupported_diagnosis"
            ]

            if unsupported and attempt == 0:
                retry_count += 1
                bad_terms: list[str] = []
                for f in unsupported:
                    term = f.get("term") or f.get("concept")
                    if term:
                        term_str = str(term).strip()
                        if not any(term_str.lower() == b.lower() for b in bad_terms):
                            bad_terms.append(term_str)
                    else:
                        detail = f.get("detail", "").strip()
                        if detail and not any(detail.lower() == b.lower() for b in bad_terms):
                            bad_terms.append(detail)

                bad_list_str = ", ".join(bad_terms)
                retry_instruction = (
                    f"Your previous answer mentioned {bad_list_str}, which is not in the report. "
                    f"Regenerate without mentioning it."
                )
                logger.warning(
                    "Unsupported diagnosis detected (attempt 0). Retrying once with instruction: %s",
                    retry_instruction,
                )
                continue

            break

        safe_response["retry_count"] = retry_count
        return safe_response
