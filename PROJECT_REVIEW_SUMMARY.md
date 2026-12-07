# MedExplain AI: Project Review Presentation Summary
**Title:** MedExplain AI: Intelligent Medical Report Analysis and Patient-Friendly Explanation System  
**Authors:** Logeshwar K S (23CDR079), Manikandan R (23CDR087), MohanKumar V (23CDR099), Naveenkumar T M (23CDR107)  
**Base Paper:** *Patient-Friendly Discharge Summaries in Korea Based on ChatGPT*, J Korean Med Sci, 2024  

## 1. Problem Statement & Objective
- **Problem:** Medical jargon, complex lab tables, and clinical abbreviations create patient anxiety and poor comprehension.
- **Objective:** Build an automated multi-agent AI pipeline translating diagnostic reports into grounded, plain-language summaries in 10 Indian languages.

## 2. System Architecture & Multi-Agent Pipeline
- **Step 1 (Ingestion & Dual OCR):** PyMuPDF for digital text; EasyOCR (2x zoom) + Groq Vision fallback for scanned documents & images.
- **Step 2 (Sanitization & Check):** `SimplificationAgent` cleans noise, truncates to 12k chars; enforces word threshold (>= 30 words).
- **Step 3 (Context Enrichment):** `MedicalEntityAgent` extracts lab parameters, medication suffixes, and clinical headers via regex.
- **Step 4 (Multi-Tier LLM):** Primary `Gemini 2.5 Flash` (temp 0.1, JSON mode) with automated fallback to `Qwen 3.6-27B` & `GPT-OSS-120B`.
- **Step 5 (Deterministic Range Validation):** `RangeValidator` normalizes Indic digits (9 scripts), matches reference ranges, and flags critical alerts.
- **Step 6 (Anti-Hallucination Safety):** `SafetyAgent` checks number grounding, fuzzy-matches tests (ratio >= 0.80), and scans 9 clinical concepts.
- **Step 7 (Conditional Retry & Delivery):** Auto-reprompts on unsupported diagnoses; delivers validated JSON and cleans temp storage.

## 3. Technology Stack
- **Frontend:** React 19, Vite 8, Tailwind CSS 3, React Router v7, Lucide Icons, Axios (Responsive UI + Print-to-PDF).
- **Backend:** Python 3.10+, FastAPI (0.115+), Uvicorn, Pydantic v2, PyMuPDF (fitz), EasyOCR (1.7.2), PyTorch, Pillow.
- **AI & Cloud APIs:** Google GenAI SDK (`gemini-2.5-flash`), Groq SDK (`qwen/qwen3.6-27b`, `openai/gpt-oss-120b`).
- **Input Formats:** PDF, JPG, PNG (<= 20MB); Multilingual: English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi.

## 4. Key Novel Features & Clinical Guardrails
1. **Deterministic Lab Range Check:** Overrules LLM hallucinated statuses using standard reference ranges and triggers emergency alerts.
2. **Zero-Hallucination Grounding:** Auto-prunes ungrounded tests, verifies extracted numbers, and executes negative-constraint retries.
3. **High-Availability Fallback:** 3-tier cascade ensures 100% inference recovery during API outages or rate limit spikes.
4. **Structured Patient Output:** Clear summary, lab table with "Rule-checked" tags, glossary, medicines guide, and doctor discussion questions.

## 5. Experimental Results & Benchmarks
| Metric | Original / Baseline | MedExplain AI | Quantitative Impact |
| :--- | :--- | :--- | :--- |
| **Reading Grade Level (FKGL)** | 15.07 (Postgraduate) | **6.95 (Middle School)** | **-8.12 Grades** (accessible to general public) |
| **Reading Ease Score (FRES)** | 31.82 (Difficult) | **80.31 (Easy)** | **+48.49 Points** readability boost |
| **Hallucination / Error Rate** | Unconstrained LLM | **0.0% (0 errors)** | Zero ungrounded numbers/diagnoses across runs |
| **Fallback Recovery Rate** | Single Provider (0%) | **100% Recovery** | Complete failover across simulated API outages |
| **Scanned Processing Latency** | Single-thread pipeline | **58.06s ± 10.15s** | EasyOCR: 71.6% (41.6s) \| Gemini 2.5: 28.4% (16.5s) |

## 6. Project Review Takeaways
- **Clinical Safety Integrity:** Non-diagnostic educational system; enforces strict disclaimers and never prescribes treatments.
- **Verification & Testing:** Validated against 500 discharge summary images and diagnostic panels (CBC, Metabolic, Lipid).
- **Future Enhancements:** On-device GPU-accelerated OCR, doctor-in-the-loop verification portal, and FHIR/HL7 hospital EHR integration.
