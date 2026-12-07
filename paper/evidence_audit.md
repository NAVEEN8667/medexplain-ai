# Evidence Audit for MedExplain AI Manuscript

This document provides a clear audit trail of the claims made in the manuscript, separating verified facts from unsupported assumptions, in compliance with the task instructions.

## 1. Project-Verified Claims (Supported by Code & Raw Data)
*   **Architecture & Data Flow:** The pipeline from text extraction (PyMuPDF/EasyOCR) to text cleaning (12,000 char clamp), entity enrichment, LLM inference, JSON repair, range validation, safety grounding, and UI presentation is fully implemented in the code (e.g., `response_agent.py`, `range_validator.py`, `safety_agent.py`).
*   **Three-Tier LLM Cascade:** The failover logic from Gemini 2.5 Flash to Groq-hosted Qwen 3.6 27B, and finally to GPT-OSS 120B, is verified in `gemini_service.py` and `groq_service.py`.
*   **Range Validator:** 13 critical thresholds and 13 standard ranges are hardcoded in `range_validator.py`. The Indic digit normalization (9 scripts) and localized emergency alerts (English, Hindi, Tamil, Telugu) are fully implemented.
*   **Safety Grounding & Retry:** The numeric grounding, fuzzy test-name matching (ratio >= 0.8), and hallucination phrase detection are implemented in `safety_agent.py`. The single-retry loop for unsupported diagnoses based on 9 condition concepts is verified in `response_agent.py`.
*   **Multilingual Support:** The frontend supports 10 languages, passed in the API payload and injected into the system prompt (`medical_prompt.py`).
*   **Readability Evaluation:** The 30-run readability evaluation comparing raw OCR text to AI output using FKGL and FRES is verified via `testing/measured/latency_readability.csv`.
*   **Latency Evaluation:** The latency numbers for OCR extraction (median 18.42s) and LLM inference (median 16.61s for Gemini, 12.52s for GPT-OSS) are drawn from `testing/measured/latency_readability.csv`.
*   **Fallback Fault-Injection:** The 16 real-world failover events (503 and 429 status codes) all being recovered by the cascade are verified in `testing/measured/real_fallback_events_v2.csv`.

## 2. Project-Documented but Unverified Claims
*   **Dataset Provenance:** The origin of the 500 images in `testing/discharge_summaries/` is undocumented. It is unknown whether they are synthetic, public, or private.
*   **Clinical Accuracy:** While the system enforces deterministic ranges, there has been no formal clinical validation or patient comprehension study to confirm that the outputs are medically safe or easily understood by actual patients.

## 3. Excluded Claims (Contradictory or Fabricated)
*   **Conversational Assistant:** Early abstracts/slides mentioned a conversational chatbot, but this is explicitly excluded as it does not exist in the codebase.
*   **Hardcoded Legacy Figures:** Former plotting scripts (`generate_fig4.py`, `generate_fig5.py`, `generate_fig6.py`) used hardcoded, fabricated numbers instead of raw evaluation data. The manuscript completely ignores these and relies entirely on the newly measured data in `testing/measured/` and the plotting scripts in `figures/final/`.
*   **Diagnostic Capabilities:** The manuscript strictly avoids claiming that the system diagnoses patients. It acts only as a text simplification and explanation tool.

## 4. Author Confirmations Required
*   **Institutional Affiliations & Corresponding Author:** Placeholders `[Department, Institution, City, Country]` and `[Corresponding author email]` have been used. Authors must replace these before submission.
*   **Dataset Licensing & Ethics:** Authors must confirm and insert appropriate data availability and ethics statements if the evaluation dataset derived from real human subjects.
