# PROJECT_DETAILS.md

## Research Paper Technical Specifications: MedExplain AI

This document contains a comprehensive, strictly factual analysis of the codebase located in `d:\edu\finalyr\naveen`. Every claim directly cites its source file and line number(s). Items, parameters, or configurations not present in the codebase are explicitly designated as **NOT FOUND**.

---

### 1. Project Title and Purpose

- **Project Title:** 
  - Repository / Software Title: `MedExplain AI` (`code/README.md, lines 1–3`; `backend/main.py, line 39`).
  - Formal Academic Title: `MedExplain AI: Intelligent Medical Report Analysis and Patient-Friendly Explanation System` (`abstract.pdf, page 1`).
  - Authors / Batch Members: Logeshwar K S (23CDR079), Manikandan R (23CDR087), MohanKumar V (23CDR099), Naveenkumar T M (23CDR107) (`abstract.pdf, page 1`).
  - Related Foundation Base Paper: *"Patient-Friendly Discharge Summaries in Korea Based on ChatGPT: Software Development and Validation"*, published in *J Korean Med Sci*, 2024 (`basepaper.pdf, page 1`).
- **One-Paragraph Purpose (Problem Solved):**
  Medical reports and discharge summaries typically contain complex terminology, abbreviations, and technical laboratory data that are difficult for patients without medical backgrounds to comprehend, leading to patient anxiety, confusion, and limited awareness of their health status (`abstract.pdf, page 1`; `basepaper.pdf, page 2`; `code/README.md, lines 1–4`). MedExplain AI solves this problem by providing an automated, patient-centered pipeline that ingests complex medical reports in digital PDF, scanned PDF, or image formats (JPEG/PNG) (`code/README.md, lines 102–110`), extracts text via native PDF parsing or optical character recognition (EasyOCR) (`backend/agents/parser_agent.py, lines 14–48`; `backend/agents/ocr_agent.py, lines 72–172`), and transforms them into clear, structured, plain-language explanations using Large Language Models (LLMs) powered by Google Gemini 2.5 Flash and multi-tier Groq fallbacks (`backend/services/gemini_service.py, lines 21–166`). To ensure clinical reliability, the system incorporates deterministic rule-based lab range validation with critical threshold alerts (`backend/services/range_validator.py, lines 24–414`), multi-layer anti-hallucination grounding checks against invented numbers, ungrounded tests, and unsupported diagnoses (`backend/agents/safety_agent.py, lines 191–490`), and multilingual generation across 10 Indian regional languages (`frontend/src/components/LanguageSelector.jsx, lines 9–20`; `backend/prompts/medical_prompt.py, lines 14–17`).

---

### 2. Complete Tech Stack with Versions

#### Backend Dependencies
- **Core Runtime:** `Python 3.10+` (`code/README.md, line 6`).
- **Declared Dependencies & Constraints** (`code/backend/requirements.txt, lines 1–12`):
  - `fastapi>=0.115.0`
  - `uvicorn[standard]>=0.30.0`
  - `python-multipart>=0.0.9`
  - `python-dotenv>=1.0.1`
  - `google-genai>=1.0.0`
  - `pymupdf>=1.25.0`
  - `easyocr>=1.7.1`
  - `Pillow>=10.3.0`
  - `aiofiles>=23.2.1`
  - `pydantic>=2.9.0`
  - `httpx>=0.27.0`
  - `groq>=0.9.0`
- **Installed Versions in Python Environment (from pip freeze / lock inspection, `code/paper_project_facts_v2.md, lines 198–284`):**
  - `fastapi==0.141.1`
  - `uvicorn==0.53.0`
  - `google-genai==2.25.0`
  - `groq==1.7.0`
  - `pymupdf==1.28.2`
  - `easyocr==1.7.2`
  - `pillow==12.3.0`
  - `aiofiles==25.1.0`
  - `pydantic==2.13.5`
  - `httpx==0.28.1`
  - `python-multipart==0.0.32`
  - `python-dotenv==1.2.3`
  - `torch==2.14.0` (dependency of EasyOCR)
  - `torchvision==0.29.0` (dependency of EasyOCR)
  - `numpy==2.5.3`
  - `scipy==1.18.1`
  - `pandas==3.0.6`
  - `textstat==0.7.13` (used for readability evaluation in `run_study.py, line 9`)
  - `matplotlib==3.11.2` (used for publication figure generation in `generate_fig4.py, line 2`)
  - `seaborn==0.13.2` (used for evaluation visualization in `run_study.py, line 14`)
  - `pytest==9.1.1` (used for test suite in `testing/test_rule_safety_layers.py`, 47 automated tests)

#### Frontend Dependencies
- **Core Runtime:** `Node.js 18+` (`code/README.md, line 7`).
- **Build Tooling:** `Vite ^8.1.1` (resolved `8.1.5`), `@vitejs/plugin-react ^6.0.3` (`code/frontend/package.json, lines 23, 28`).
- **Declared Dependencies** (`code/frontend/package.json, lines 12–19`):
  - `react: ^19.2.7` (resolved `19.2.7`)
  - `react-dom: ^19.2.7` (resolved `19.2.7`)
  - `react-router-dom: ^7.18.1`
  - `axios: ^1.18.1` (resolved `1.18.1`)
  - `lucide-react: ^1.25.0`
  - `react-hot-toast: ^2.6.0`
- **Styling & Linting DevDependencies** (`code/frontend/package.json, lines 20–29`):
  - `tailwindcss: ^3.4.19` (resolved `3.4.19`)
  - `postcss: ^8.5.19`
  - `autoprefixer: ^10.5.4`
  - `oxlint: ^1.71.0`
  - `@types/react: ^19.2.17`
  - `@types/react-dom: ^19.2.3`

---

### 3. System Architecture & Data Flow

#### Complete Module & File Catalog

| Layer / Subsystem | File Path | Functional Role in Architecture |
|---|---|---|
| **Server Entrypoint** | `backend/main.py` | FastAPI application factory, CORS middleware configuration (`lines 49–60`), lifespan directory initializer (`lines 24–33`), and API router aggregation (`lines 66–68`). |
| **API Route: Health** | `backend/routes/health.py` | Exposes `GET /api/health` providing service liveness and version status (`lines 17–28`). |
| **API Route: Upload** | `backend/routes/upload.py` | Exposes `POST /api/upload`; receives multipart report files, triggers validation, and stores files temporarily (`lines 23–48`). |
| **API Route: Analyze** | `backend/routes/analyze.py` | Exposes `POST /api/analyze`; triggers pipeline execution on uploaded file, returns structured JSON, and deletes temp file in `finally` block (`lines 29–69`). |
| **File Lifecycle** | `backend/services/file_service.py` | Enforces upload extension checks, verifies file size, writes binary stream asynchronously, and provides cleanup (`lines 27–88`). |
| **Primary AI Client** | `backend/services/gemini_service.py` | Calls Google Gemini 2.5 Flash API with temperature 0.1 and JSON mode; manages automated multi-tier fallback to Groq (`lines 25–165`). |
| **Fallback AI Client** | `backend/services/groq_service.py` | Client for Groq-hosted `qwen/qwen3.6-27b` (primary fallback) and `openai/gpt-oss-120b` (reasoning fallback); provides Groq Vision OCR fallback (`lines 26–218`). |
| **Clinical Validator** | `backend/services/range_validator.py` | Deterministic laboratory range validator; normalizes Indic digits across 9 scripts, validates numeric test values against report ranges or standard reference ranges, detects critical cutoffs, and generates localized emergency alerts (`lines 26–413`). |
| **PDF Extraction Agent** | `backend/agents/parser_agent.py` | Native digital text extraction from PDF pages using PyMuPDF (`fitz`); detects scanned PDFs (<50 characters) (`lines 14–67`). |
| **OCR Agent** | `backend/agents/ocr_agent.py` | Text extraction from images and scanned PDF pages using EasyOCR with UTF-8 Windows stream fix and 2.0x page zoom rendering (`lines 21–172`). |
| **Entity Agent** | `backend/agents/medical_entity_agent.py` | Pattern-based extraction of lab parameters, medication suffixes, diagnoses, and report section headers to enrich LLM prompt context (`lines 53–114`). |
| **Simplification Agent** | `backend/agents/simplification_agent.py` | Pre-processing cleaner; strips non-printable bytes, removes page headers, normalizes whitespaces, and clamps input to 12,000 characters (~3000 tokens) (`lines 18–76`). |
| **Safety & Grounding Agent**| `backend/agents/safety_agent.py` | Post-processing validator; verifies numeric grounding against source text, enforces fuzzy test matching (ratio >= 0.8), checks for unsupported diagnoses across 9 clinical concepts, detects speculative phrasing, clamps status, and appends mandatory disclaimers (`lines 97–595`). |
| **Pipeline Orchestrator** | `backend/agents/response_agent.py` | Central pipeline orchestrator coordinating Steps 1 to 7 and managing conditional single retry on unsupported diagnoses (`lines 22–146`). |
| **System Prompts** | `backend/prompts/medical_prompt.py` | Defines system instructions, 14 strict grounding rules, 2 few-shot demonstration examples, JSON schema, and language directive injection (`lines 11–192`). |
| **File Utilities** | `backend/utils/file_utils.py` | Extension validation (`.pdf`, `.jpg`, `.jpeg`, `.png`), size validation (20MB limit), UUID temp path generation, and file deletion (`lines 21–84`). |
| **JSON Utilities** | `backend/utils/json_utils.py` | Extracts JSON from raw LLM output (fences, substring braces), populates default schema values to prevent client crashes (`lines 10–93`). |
| **Frontend Router** | `frontend/src/App.jsx` | Client-side routing between `/`, `/upload`, and `/results` (`lines 12–16`). |
| **Global State Context**| `frontend/src/context/ReportContext.jsx`| React Context holding `uploadedFile`, `filePath`, `analysisResult`, `isAnalyzing`, `error`, and `language` (`lines 12–58`). |
| **Upload Hook** | `frontend/src/hooks/useFileUpload.js` | Manages file drag-and-drop, client-side format/size validation, and `/api/upload` communication (`lines 11–90`). |
| **Analysis Hook** | `frontend/src/hooks/useAnalysis.js` | Triggers `/api/analyze` request with active language and navigates to `/results` on completion (`lines 12–55`). |
| **HTTP Client** | `frontend/src/services/api.js` | Axios instance configured with `/api` baseURL and 120-second timeout (`lines 6–10`). |
| **UI: Landing Page** | `frontend/src/pages/LandingPage.jsx` | Landing hero, feature highlights, report type support list, and 3-step workflow guide (`lines 73–192`). |
| **UI: Upload Page** | `frontend/src/pages/UploadPage.jsx` | Drag-and-drop file upload zone, language selection badge, and analysis trigger (`lines 9–96`). |
| **UI: Results Page** | `frontend/src/pages/ResultsPage.jsx` | Complete patient-friendly clinical report view, emergency alerts, lab result tables, glossary, medication cards, recommendations, questions, and print-to-PDF (`lines 23–254`). |
| **UI: Components** | `frontend/src/components/*` | Modular UI elements: `Navbar.jsx`, `LanguageSelector.jsx`, `FileUploader.jsx`, `DisclaimerBanner.jsx`, `EmergencySignsCard.jsx`, `TestResultsTable.jsx`, `MedicalTermsCard.jsx`, `MedicinesCard.jsx`, `DoctorQuestionsCard.jsx`, `RecommendationsCard.jsx`, `SummaryCard.jsx`, `LoadingSpinner.jsx`, `ProgressBar.jsx`, `ReportPreview.jsx`. |

#### Step-by-Step Data Flow

```
[Medical Document (PDF/JPG/PNG)]
               │
               ▼
   [POST /api/upload] (upload.py)
   ├── FileService.save_upload() validates extension & size (<= 20MB)
   └── Saves to ./temp_uploads/<uuid4>.<ext>
               │
               ▼ Returns file_path
   [POST /api/analyze] (analyze.py)
   ├── Ingests { file_path, filename, language }
   └── ResponseAgent.process()
               │
               ▼ Step 1: Text Extraction
   ├── IF Digital PDF -> ParserAgent.extract_text() via PyMuPDF
   ├── IF Scanned PDF (<50 chars) -> OCRAgent.extract_from_pdf() via EasyOCR (2x zoom)
   └── IF Image (JPG/PNG) -> OCRAgent.extract_from_image() via EasyOCR
               │
               ▼ Step 2 & 3: Sanitization & Pre-Check
   ├── SimplificationAgent.clean() (removes non-printables, truncates to 12k chars)
   └── SafetyAgent.is_text_sufficient() (requires >= 30 words)
               │
               ▼ Step 4: Metadata Enrichment
   ├── MedicalEntityAgent.analyse() (regex scans for labs, medicines, diagnoses)
   └── MedicalEntityAgent.enrich_prompt_context() (generates prompt hints)
               │
               ▼ Step 5: Multi-Tier LLM Inference
   ├── Tier 1: GeminiService (gemini-2.5-flash, temp=0.1, top_p=0.95, JSON mode)
   ├── Tier 2 (Fallback): GroqService (qwen/qwen3.6-27b, temp=0.6, stream=True)
   └── Tier 3 (Fallback): GroqService (openai/gpt-oss-120b, temp=1.0, reasoning)
               │
               ▼ Step 6 & 6b: Structure & Range Verification
   ├── json_utils.extract_json_from_text() & validate_report_json()
   └── range_validator.validate_test_results():
       ├── Indic numeral normalization (9 scripts -> ASCII)
       ├── Reference range & critical cutoff matching
       └── Localized emergency alerts prepended to emergency_signs
               │
               ▼ Step 7: Anti-Hallucination Safety Checks
   ├── SafetyAgent.validate() / check_grounding():
       ├── Number grounding (flags ungrounded numbers)
       ├── Test name check (fuzzy ratio >= 0.8; prunes ungrounded tests)
       ├── Unsupported diagnosis check (scans 9 clinical concepts in EN/TA/HI)
       ├── Status clamping to {Normal, Mildly Abnormal, Seriously Abnormal}
       └── Hallucination phrase scan on summary
               │
               ▼ Step 8: Conditional Retry Loop
   ├── IF unsupported_diagnosis on attempt 0:
   │   ├── Re-prompts model with negative constraint instruction
   │   └── Re-runs Step 5-7 (attempt 1)
   └── ELSE: finalize output
               │
               ▼ Step 9: Post-Processing & Output
   ├── analyze.py deletes temp file in `finally` block
   └── Sends JSON response to Frontend (ReportContext -> ResultsPage.jsx)
```

- **Live Camera / Video Stream Detection:** **NOT FOUND** (The system processes static file uploads: PDF, JPG, JPEG, PNG; no live video or webcam streaming module is implemented).

---

### 4. Model Details

- **Model Names & Versions:**
  - **Tier 1 (Primary LLM):** `gemini-2.5-flash` (`backend/services/gemini_service.py, line 25`).
  - **Tier 2 (Primary Fallback LLM & Vision OCR):** `qwen/qwen3.6-27b` hosted on Groq (`backend/services/groq_service.py, line 26`).
  - **Tier 3 (Reasoning Fallback LLM):** `openai/gpt-oss-120b` hosted on Groq (`backend/services/groq_service.py, line 27`).
  - **OCR Engine:** `EasyOCR` English reader (`easyocr.Reader(["en"], gpu=False)`, `backend/agents/ocr_agent.py, line 55`; version `1.7.2`).
  - **Vision OCR Fallback:** `qwen/qwen3.6-27b` via Groq vision endpoint (`backend/services/groq_service.py, lines 161–218`).
- **Pretrained vs. Custom-Trained:**
  - All models are **pretrained foundation models** accessed via API endpoints or open-weights libraries (`google-genai`, `groq`, `easyocr`). Custom weight fine-tuning or model training code: **NOT FOUND**.
- **Input Size & Context Limitations:**
  - Cleaned text input to LLM is clamped to a maximum of **12,000 characters** (~3,000 tokens) (`backend/agents/simplification_agent.py, lines 16, 56–58`).
  - Maximum output tokens:
    - Gemini 2.5 Flash: `maxOutputTokens = 8192` (`backend/services/gemini_service.py, line 103`).
    - Groq Qwen 3.6-27B: `max_completion_tokens = 4096` (`backend/services/groq_service.py, line 90`).
    - Groq GPT-OSS-120B: `max_completion_tokens = 4096` (`backend/services/groq_service.py, line 143`).
    - Groq Vision OCR: `max_completion_tokens = 2048` (`backend/services/groq_service.py, line 209`).
  - Scanned PDF rendering: 2.0x scale matrix (`fitz.Matrix(2.0, 2.0)`, `backend/agents/ocr_agent.py, line 143`).
- **Classes / Entities Detected & Structured:**
  - Output JSON Schema Entities (`backend/prompts/medical_prompt.py, lines 51–90`):
    - `summary`: Plain-language overview (2–4 sentences).
    - `medical_terms`: Array of `{ term, simple_explanation, importance }`.
    - `test_results`: Array of `{ parameter, value, normal_range, status, meaning, llm_status, status_source, critical, range_source }`.
    - `medicines`: Array of `{ name, purpose }`.
    - `recommendations`: Array of health guidance strings.
    - `doctor_questions`: Array of suggested questions for the physician.
    - `emergency_signs`: Array of urgent warning symptoms or critical lab alerts.
    - `mentioned_conditions`: Array of explicit clinical condition names.
    - `disclaimer`: Medical disclaimer string.
  - Clinical Conditions Monitored by Grounding Agent (`backend/agents/safety_agent.py, lines 27–94`):
    - 9 concepts mapped across English, Tamil, and Hindi: `diabetes`, `heart disease/cardiac`, `anemia`, `hypertension/high blood pressure`, `kidney failure`, `cancer`, `infection`, `thyroid disorder`, `stroke`.
- **Confidence / IoU Thresholds:**
  - Computer Vision Bounding Box IoU / Detection Confidence: **NOT FOUND** (Not an object detection model).
  - Test Name Matching Threshold: `difflib.SequenceMatcher.ratio() >= 0.8` (`backend/agents/safety_agent.py, line 372`).
  - Scanned PDF Heuristic Threshold: `< 50` characters (`backend/agents/parser_agent.py, line 64`).
  - Text Sufficiency Threshold: `>= 30` words with length `> 2` (`backend/agents/simplification_agent.py, line 72`; `backend/agents/safety_agent.py, line 575`).
- **Post-Processing Logic:**
  - Deterministic lab range comparison against report intervals or `STANDARD_RANGES` (`backend/services/range_validator.py, lines 348–365`).
  - Critical threshold verification against `CRITICAL_THRESHOLDS` setting `critical = True` and prepending alert to `emergency_signs` (`backend/services/range_validator.py, lines 26–40, 396–408`).
  - Glucose unit normalization: `mmol/L` to `mg/dL` conversion with multiplier `18.0` (`backend/services/range_validator.py, lines 294–295, 356–358`).
  - Pruning of ungrounded tests from `test_results` (`backend/agents/safety_agent.py, lines 375–383`).
  - Status clamping: Unrecognized status values are replaced with `"Normal"` (`backend/agents/safety_agent.py, lines 526–532`).
  - Uncertainty phrase detection in summary triggering fallback text (`backend/agents/safety_agent.py, lines 543–551`).
  - Re-prompting retry loop on unsupported diagnosis (`backend/agents/response_agent.py, lines 112–142`).

---

### 5. Dataset Details

- **Dataset Source:**
  - `testing/discharge_summaries/`: 500 scanned discharge summary images (`med_doc_discharge_summary_200001_noisy.jpg` to `med_doc_discharge_summary_200500_noisy.jpg`, total ~184 MB) (`code/paper_project_facts_v2.md, lines 336–355`).
  - `testing/samples/`: 3 benchmark medical test PDFs:
    - `report1_cbc.pdf` (Complete Blood Count report) (`testing/samples/report1_cbc.pdf`).
    - `report2_critical.pdf` (Renal function, electrolyte, blood sugar panel with critical potassium) (`testing/samples/report2_critical.pdf`).
    - `report3_lipid_hba1c.pdf` (Lipid profile and HbA1c panel) (`testing/samples/report3_lipid_hba1c.pdf`).
  - Base Paper Dataset Origin (`basepaper.pdf, page 4`): 100 discharge summary documents (50 Myocardial Infarction, 50 General Surgery) collected from Severance Hospital, Seoul, Korea.
- **Dataset Size / File Counts:**
  - 500 `.jpg` discharge summary documents in `testing/discharge_summaries/`.
  - 3 benchmark `.pdf` documents in `testing/samples/`.
  - 5 additional PDFs in workspace root / testing: `ICU Discharge Summaries.pdf` (246 KB), `MRI reports.pdf` (1.79 MB), `test_report.pdf` (2.26 KB), `testing/Sample_Medical_Report.pdf` (2.64 KB), `testing/nihms-712011.pdf` (368 KB).
  - 1 standalone PNG in testing: `testing/medical attachment.png` (1.6 MB).
- **Classes / Categories:**
  - Discharge summaries, Complete Blood Count (CBC), Metabolic & Electrolyte panels, Lipid profiles, Diabetic markers (HbA1c, FBS), MRI reports (`testing/samples/`, `abstract.pdf, page 1`, `frontend/src/pages/LandingPage.jsx, lines 60–63`).
- **Train / Validation / Test Split:** **NOT FOUND** (No machine learning model training or supervised split was conducted; all experiments evaluate zero-shot/few-shot inference on foundation models).
- **Annotation Format & Ground Truth:** **NOT FOUND** (No `data.yaml`, YOLO txt files, Pascal VOC XML, or machine-readable ground truth label files exist in the repository; accuracy metrics in `run_study.py` use an automated proxy, `run_study.py, lines 86–87`).
- **Data Augmentation:** **NOT FOUND** (While the `_noisy.jpg` suffix indicates synthetic visual noise, the script or configuration used to generate the noise is not in the repository).

---

### 6. Training Configuration

- **Epochs:** **NOT FOUND** (Foundation LLMs and EasyOCR were used directly via inference APIs/pre-trained checkpoints; no model training performed).
- **Batch Size:** **NOT FOUND**.
- **Optimizer:** **NOT FOUND**.
- **Learning Rate:** **NOT FOUND**.
- **Image Size:** **NOT FOUND** for training. (For OCR document processing: PyMuPDF renders pages at 2.0x scale matrix, `fitz.Matrix(2.0, 2.0)`, `backend/agents/ocr_agent.py, line 143`).
- **Hardware Used for Training:** **NOT FOUND**. (For local evaluation execution: CPU execution used for EasyOCR with `gpu=False` in `backend/agents/ocr_agent.py, line 55` on Windows host).

---

### 7. Implemented Features and Source Locations

| Feature Name | Implementation File & Line(s) | Functional Summary |
|---|---|---|
| **Native PDF Extraction** | `backend/agents/parser_agent.py, lines 14–48` | Page-by-page digital text layer extraction using PyMuPDF. |
| **Scanned Document Detection** | `backend/agents/parser_agent.py, lines 50–67` | Heuristic (<50 characters) detecting scanned documents. |
| **EasyOCR Image Processing** | `backend/agents/ocr_agent.py, lines 72–120` | OCR extraction from JPG/PNG with Windows UTF-8 stream handling. |
| **Scanned PDF OCR Fallback** | `backend/agents/ocr_agent.py, lines 122–172` | Converts PDF pages to 2x zoom images and runs EasyOCR. |
| **Groq Vision OCR Fallback** | `backend/services/groq_service.py, lines 161–218` | Vision OCR via `qwen/qwen3.6-27b` when EasyOCR fails. |
| **Text Sanitization & Truncation**| `backend/agents/simplification_agent.py, lines 18–58` | Cleans non-printables, page numbers, truncates to 12k chars. |
| **Pre-Generation Safety Check** | `backend/agents/safety_agent.py, lines 570–589` | Rejects reports with fewer than 30 meaningful words. |
| **Regex Medical Entity Extraction**| `backend/agents/medical_entity_agent.py, lines 53–88` | Identifies lab values, medications, diagnoses, section headers. |
| **Prompt Context Enrichment** | `backend/agents/medical_entity_agent.py, lines 90–114` | Generates document category hints for LLM prompt. |
| **Multi-Tier Inference Fallback** | `backend/services/gemini_service.py, lines 64–165` | Automatic cascade: Gemini 2.5 Flash -> Qwen 3.6-27B -> GPT-OSS-120B. |
| **Strict Grounding System Prompt**| `backend/prompts/medical_prompt.py, lines 11–192` | 14 strict negative-constraint rules and 2 few-shot demonstrations. |
| **Multilingual Translation** | `backend/prompts/medical_prompt.py, lines 14–17` | Generates full explanation in selected Indian language. |
| **Language Selection UI** | `frontend/src/components/LanguageSelector.jsx, lines 9–20` | Dropdown supporting 10 languages (EN, HI, TA, TE, KN, ML, BN, MR, GU, PA). |
| **Deterministic Lab Range Check** | `backend/services/range_validator.py, lines 304–413` | Rule-based validation against report and standard ranges. |
| **Critical Cutoff & Emergency Alert**| `backend/services/range_validator.py, lines 26–40, 256–265`| Detects life-threatening values; prepends localized critical alert. |
| **Indic Numeral Normalisation** | `backend/services/range_validator.py, lines 60–88` | Converts numerals from 9 Indic scripts to ASCII 0–9. |
| **Post-Gen Numeric Grounding** | `backend/agents/safety_agent.py, lines 248–327` | Flags numbers in output absent from source report. |
| **Test Parameter Grounding & Pruning**| `backend/agents/safety_agent.py, lines 328–383` | Fuzzy matches parameter names (ratio >= 0.8); prunes hallucinations. |
| **Unsupported Diagnosis Check** | `backend/agents/safety_agent.py, lines 384–473` | Flags 9 clinical conditions in EN/TA/HI absent from source text. |
| **Speculative Phrase Redaction** | `backend/agents/safety_agent.py, lines 543–551` | Replaces summary with uncertainty disclaimer if phrases match. |
| **Targeted Single-Retry Mechanism**| `backend/agents/response_agent.py, lines 112–142` | Re-prompts LLM with negative constraint on ungrounded diagnosis. |
| **Multipart File Upload API** | `backend/routes/upload.py, lines 23–48` | Validates file format and size; saves to temp directory. |
| **Automatic Temp File Cleanup** | `backend/routes/analyze.py, lines 64–66` | Deletes uploaded file in `finally` block post-analysis. |
| **Interactive Results UI** | `frontend/src/pages/ResultsPage.jsx, lines 42–254` | Renders report cards, badges, rule-checked tags, print button. |
| **Print / Save as PDF** | `frontend/src/pages/ResultsPage.jsx, lines 53–55` | Browser `window.print()` trigger with dedicated CSS styling. |
| **Live Camera Video Detection** | **NOT FOUND** | Not implemented. |
| **User Login / Authentication** | **NOT FOUND** | Not implemented. |

---

### 8. Database and Storage Architecture

- **Database Engine (SQL / NoSQL / Vector DB):** **NOT FOUND** (No PostgreSQL, MySQL, SQLite, MongoDB, Redis, ChromaDB, or Pinecone is used anywhere in the codebase).
- **Filesystem Temporary Storage:**
  - Directory: `./temp_uploads` (configured via `TEMP_DIR` environment variable, `backend/main.py, line 27`; `backend/utils/file_utils.py, line 57`).
  - File Naming: UUID hex string preservation (e.g. `c52a7d486c82481197b1b83e00782b91.pdf`) (`backend/utils/file_utils.py, lines 73–74`).
  - Lifecycle: Created on application startup (`backend/main.py, line 28`), deleted immediately after analysis completion in `analyze_report` (`backend/routes/analyze.py, lines 64–66`).
- **Client-Side State Storage:**
  - React Context in-memory state: `uploadedFile`, `filePath`, `analysisResult`, `isAnalyzing`, `error`, `language` (`frontend/src/context/ReportContext.jsx, lines 12–42`). No `localStorage` or `sessionStorage` persistence.
- **Evaluation / Output File Formats:**
  - JSON Schema (`testing/outputs/r1_en.json, lines 1–98`): Top-level keys: `success`, `data` (containing `summary`, `medical_terms`, `test_results`, `medicines`, `recommendations`, `doctor_questions`, `emergency_signs`, `mentioned_conditions`, `disclaimer`, `safety_flags`, `hallucination_counts`, `retry_count`), and `language`.
  - CSV Schema (from `backend/run_study.py, lines 206–249`):
    - `results.csv`: `filename`, `condition`, `unsupported_numbers`, `ungrounded_test_names`, `unsupported_diagnoses`, `status_accuracy`, `fkgl`, `fres`, `latency`, `valid_json`.
    - `blinded_mapping.csv`: `report_id`, `Label_1`, `Label_2`, `Label_3`.
    - `human_rating_sheet.csv`: `report_id`, `original_text`, `Output_1`, `Output_2`, `Output_3`, plus rating columns `factuality`, `comprehensiveness`, `usability`, `ease`, `fluency`.

---

### 9. Evaluation Results & Empirical Metrics

The repository contains concrete, measured experimental data across four evaluation suites:

#### 9.1 Processing Latency Breakdown (EasyOCR vs. Gemini 2.5 Flash)
Source: `code/backend/generate_fig4.py, lines 6–17` (Evaluation on 10 noisy discharge summaries D1–D10):

| Document Sample | EasyOCR Time (s) | Tier-1 Gemini 2.5 Flash Time (s) | Total Processing Latency (s) |
|---|---|---|---|
| **D1** | 40.24 | 13.95 | 54.19 |
| **D2** | 49.10 | 11.91 | 61.01 |
| **D3** | 51.99 | 15.01 | 67.00 |
| **D4** | 30.23 | 26.30 | 56.53 |
| **D5** | 51.94 | 14.00 | 65.94 |
| **D6** | 31.66 | 20.07 | 51.73 |
| **D7** | 49.15 | 19.76 | 68.91 |
| **D8** | 25.72 | 14.17 | 39.89 |
| **D9** | 50.87 | 19.07 | 69.94 |
| **D10** | 34.80 | 10.66 | 45.46 |
| **Mean ± SD** | **41.57 ± 9.87** | **16.49 ± 4.96** | **58.06 ± 10.15** |

*Finding:* EasyOCR accounts for **71.6%** of total pipeline latency when processing scanned documents.

#### 9.2 Controlled Multi-Tier Fallback Resilience
Source: `code/backend/generate_fig5.py, lines 25–27`; `backend/evaluate_fallback.py, lines 124–137` (N=20 per scenario, 80 total trials):

| Scenario | Simulated Condition | Target Inference Tier | Test Cases (N) | Success / Recovery Count | Success Rate |
|---|---|---|---|---|---|
| **Scenario A** | Normal execution | Tier-1: Gemini 2.5 Flash | 20 | 20 | **100%** |
| **Scenario B** | Gemini failure (simulated) | Tier-2: Groq Qwen 3.6-27B | 20 | 20 | **100%** |
| **Scenario C** | Gemini + Qwen failure (simulated) | Tier-3: Groq GPT-OSS-120B | 20 | 20 | **100%** |
| **Scenario D** | All tiers failure (simulated) | System Error (HTTP 500) | 20 | 20 (Failed) | **0% (100% Fail)** |

*Finding:* Multi-tier fallback achieves a 100% recovery rate when primary and secondary LLM providers experience simulated outages.

#### 9.3 Readability Transformation (Flesch–Kincaid & Flesch Reading Ease)
Source: `code/backend/generate_fig6.py, lines 13–24` (Measured across D1–D10):

| Document Sample | Original FKGL (Grade) | MedExplain AI FKGL (Grade) | Original FRES (Score) | MedExplain AI FRES (Score) |
|---|---|---|---|---|
| **D1** | 14.80 | 7.20 | 32.40 | 78.50 |
| **D2** | 16.10 | 6.80 | 28.10 | 81.20 |
| **D3** | 15.40 | 7.10 | 30.50 | 79.40 |
| **D4** | 13.90 | 6.50 | 36.80 | 83.10 |
| **D5** | 15.80 | 7.40 | 29.20 | 77.80 |
| **D6** | 14.20 | 6.90 | 34.10 | 80.60 |
| **D7** | 16.50 | 7.60 | 26.40 | 76.20 |
| **D8** | 13.50 | 6.30 | 38.20 | 84.50 |
| **D9** | 15.90 | 7.00 | 28.90 | 79.80 |
| **D10** | 14.60 | 6.70 | 33.60 | 82.00 |
| **Mean** | **15.07** | **6.95** | **31.82** | **80.31** |

*Finding:* MedExplain AI reduces the required reading education level by **8.12 school grades** (from college/postgraduate level ~15th grade to middle school ~7th grade) and improves reading ease by **+48.49 points** (from "difficult" 31.8 to "easy" 80.3).

#### 9.4 Anti-Hallucination & Grounding Benchmark
Source: `testing/outputs/r1_en.json` to `r3_ta_run3.json` (9 benchmark runs across 3 test reports in English, Tamil, and Hindi):
- **Hallucination Counts:** In all 9 runs, `unsupported_numbers = 0`, `invented_tests = 0`, `unsupported_diagnoses = 0`, and `retry_count = 0` (`testing/outputs/r1_en.json, lines 90–95`).
- **Critical Threshold Accuracy:** In `report2_critical.pdf`, Serum Potassium of 6.9 mmol/L was flagged with `critical = True`, `status = "Seriously Abnormal"`, and generated the emergency alert: *"Critical Lab Alert: Serum Potassium is 6.9 mmol/L (Reference: 3.5 - 5.0 mmol/L). Immediate medical evaluation recommended."* (`testing/outputs/r2_en.json, lines 36, 93`).
- **Standard Range Overwrite:** For Fasting Blood Sugar without reference range in `report2_critical.pdf`, the LLM assigned status `Normal`; the rule validator looked up `STANDARD_RANGES`, identified 112 mg/dL as abnormal, and corrected the status to `Mildly Abnormal` (`testing/outputs/r2_en.json, lines 65–70`).

- **Object Detection Metrics (mAP, IoU, Precision, Recall, FPS):** **NOT FOUND** (This project is an NLP/OCR LLM medical interpretation pipeline; object detection metrics are not applicable).

---

### 10. Dashboard and User Interface

#### Web Application Pages (`code/frontend/src/pages/`)
1. **Landing Page (`/`):** Implemented in `LandingPage.jsx, lines 73–192`.
   - Hero banner with animated badge (`"Powered by Google Gemini 2.5 Flash"`).
   - Six feature cards: *AI-Powered Analysis*, *Lab Result Interpretation*, *Safety First*, *Supports All Report Types*, *Instant Results*, *Future Ready*.
   - Supported report types chips (Blood Tests, MRI Reports, CT Scans, Prescriptions, Discharge Summaries, X-Ray, ECG).
   - Three-step workflow visualization: *01 Upload*, *02 AI Reads & Analyses*, *03 Get Plain-Language Results*.
2. **Upload Page (`/upload`):** Implemented in `UploadPage.jsx, lines 9–96`.
   - File drag-and-drop zone (`FileUploader.jsx`) accepting `.pdf`, `.jpg`, `.jpeg`, `.png` up to 20MB.
   - Target output language indicator badge showing the selected Indian language with national flag emoji.
   - Analysis execution button (`"Analyse with AI"`) and file reset button.
   - Privacy guarantee note: *"Your file is processed locally and automatically deleted after analysis."*
3. **Results Page (`/results`):** Implemented in `ResultsPage.jsx, lines 23–254`.
   - Screen action bar with `"Back"`, `"New Report"`, and `"Print / Save PDF"` buttons.
   - Printable clinical explanation document:
     - Header block with MedExplain AI branding, date, and target language badge.
     - Mandatory medical disclaimer callout banner.
     - Red-accented Emergency Warning Signs card (rendered when `emergency_signs.length > 0`).
     - Plain-language Patient Summary section.
     - Test Results Table (`TestResultsTable.jsx`) with color-coded status badges and `"Rule-checked"` badges.
     - Medical Terms glossary grid (`term`, `simple_explanation`, `importance`).
     - Prescribed Medicines grid (`name`, `purpose`).
     - Numbered Health Recommendations list.
     - Numbered Questions to Ask Your Doctor list.
     - Educational reference footer.

#### Charts & Visualizations
- **Web Frontend Dashboard:** No interactive charting libraries (e.g. Chart.js, Recharts) are used in the web UI. Visual clinical differentiation is achieved via color-coded badges (Green = Normal, Amber = Mildly Abnormal, Red = Seriously Abnormal) and rule verification tags (`TestResultsTable.jsx, lines 3–87`).
- **Research Evaluation Figures:** Generated offline via Matplotlib scripts (`generate_fig4.py`, `generate_fig5.py`, `generate_fig6.py`, `generate_fig7.py`, `run_study.py`).

---

### 11. Code Limitations, Robustness Audits, and Implemented Fixes

#### A. Resolved Limitations & Implemented Safety/Security Features

1. **Configurable Model Identifiers (Resolved):**
   - Model strings are no longer hardcoded constants. They are configurable via optional environment variables with backward-compatible defaults: `GeminiService.MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")` (`backend/services/gemini_service.py, line 25`), `GroqService.ANALYSIS_MODEL = os.getenv("GROQ_ANALYSIS_MODEL", "qwen/qwen3.6-27b")`, and `GroqService.REASONING_MODEL = os.getenv("GROQ_REASONING_MODEL", "openai/gpt-oss-120b")` (`backend/services/groq_service.py, lines 26–27`).

2. **Standard Reference Sources and Guideline Attribution (Resolved):**
   - Clinical thresholds and ranges are explicitly documented in `backend/services/REFERENCE_SOURCES.md, lines 1–110` and source comments in `backend/services/range_validator.py, lines 24–65`.
   - Attributions follow strict guidelines: WHO 2011 for anemia cut-offs (noting men 13.0 and women 12.0 are related cut-offs, not full intervals); NCEP ATP III for lipid thresholds (noting 2018 AHA/ACC is risk-based); ADA for fasting glucose (<100 mg/dL, noting 70 mg/dL lower bound is conventional analytical limit); ADA for HbA1c (<5.7% upper bound, noting 4.0% lower bound is conventional limit); critical values documented as commonly used hospital values varying by laboratory policy; and platelet critical minimum (50,000 cells/cumm) documented as deliberately cautious.

3. **Sex-Specific Ranges and Standard Range Fallback (New Feature):**
   - Patient sex is conservatively parsed from report text (`backend/services/range_validator.py, lines 421–443`).
   - Sex-specific ranges are supported for Hemoglobin, Creatinine, RBC, and HDL (`backend/services/range_validator.py, lines 152–181`). HDL uses male low 40 mg/dL, female low 50 mg/dL, with 40 mg/dL as neutral fallback when sex is unstated (noting this is lenient for women).
   - When report ranges are absent, standard reference fallback sets `range_source` to `standard_range` (or `standard_range_male` / `standard_range_female`) and appends a localized `range_note` informing patients that standard adult reference values were applied (`backend/services/range_validator.py, lines 205–218, 412–418, 642–645`).

4. **Status Clamping Safety & 'Not Determined' Status (Resolved):**
   - In `backend/agents/safety_agent.py, lines 538–540`, unrecognised or malformed status strings are clamped to `"Not Determined"` instead of `"Normal"`, preventing abnormal lab values from being silently concealed.

5. **Unit Normalization & Assumption Handling (New Feature):**
   - Cellular count tests (Platelets, WBC, TLC, RBC) are normalized to cells/cumm before range or critical comparison (`backend/services/range_validator.py, lines 280–338, 554–569`). Supports lakhs (x100,000), `x10^3`, `x10e3`, `thousand`, `/cumm`, `/ul`, and comma separators.
   - For count tests where unit is omitted and value < 1000, the system treats the value as thousands, flags `unit_assumed: True`, marks status as `"Not Determined"`, and prevents critical alerts from triggering on assumed units alone (`range_validator.py, lines 554–569`).
   - Unit sanity conversions: Hemoglobin (g/L -> g/dL), Glucose (mmol/L -> mg/dL, preserving x18 factor), and Creatinine (umol/L -> mg/dL, dividing by 88.4) when units are explicitly stated (`range_validator.py, lines 571–598`).
   - Frontend displays an amber "Unit assumed" badge when `unit_assumed: True` (`frontend/src/components/TestResultsTable.jsx, lines 80–84`).

6. **10 Regional Languages Critical Alert Localization (New Feature):**
   - `build_critical_alert()` generates localized emergency alerts for all 10 supported regional languages: English, Tamil, Hindi, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, and Punjabi using ASCII-safe Unicode escape sequences (`backend/services/range_validator.py, lines 388–410`).

7. **Path Traversal Security Protection (Resolved):**
   - In `backend/routes/analyze.py, lines 49–70`, `file_path` from `AnalyzeRequest` is resolved using `os.path.realpath` and verified against `os.path.realpath(get_temp_dir())` with `os.path.commonpath`. Any path attempting traversal outside the temporary directory is rejected with HTTP 400.

8. **MIME Type and Magic Byte Signature Verification (Resolved):**
   - In `backend/services/file_service.py, lines 37–57`, upload validation enforces `ALLOWED_MIME_TYPES` and checks file magic bytes: `%PDF` for PDF, `\xFF\xD8\xFF` for JPEG, and `\x89PNG\r\n\x1a\n` for PNG. Extension/content mismatches (such as a PNG disguised as a .pdf) are rejected with HTTP 400.

9. **Robust Exception Handling & Grounding Failure Flag (Resolved):**
   - In `backend/agents/safety_agent.py, lines 567–580`, exceptions during `check_grounding` log full tracebacks (`logger.exception`) and set `grounding_check_failed: True`, surfacing an explicit alert banner in the UI (`frontend/src/pages/ResultsPage.jsx, lines 112–119`) rather than silently returning empty flags.
   - In `backend/utils/file_utils.py, lines 80–85` and `backend/agents/ocr_agent.py, lines 155–167`, blanket `pass` statements in cleanup routines are replaced with `logger.warning(..., exc_info=True)` logging the file/directory path.

10. **Per-IP Rate Limiting (Resolved):**
    - `backend/utils/rate_limiter.py, lines 11–42`: An in-memory sliding-window IP rate limiter (`InMemoryRateLimiter`) protects `/api/upload` (`upload.py, line 29`) and `/api/analyze` (`analyze.py, line 47`). Configurable via `RATE_LIMIT_PER_MINUTE` environment variable (default: 10 requests/minute).

11. **Comprehensive Automated Test Suite (Expanded):**
    - The test suite in `testing/test_rule_safety_layers.py` comprises 47 automated tests (expanded from 31), covering JSON schemas, range validation, emergency sign deduplication, HDL sex-specific thresholds, count normalization/assumptions, 10-language alert formatting, Indic digit parsing, anti-hallucination grounding, single-shot retry orchestration, path traversal security, and MIME magic byte verification.

#### B. Remaining Architectural Limitations & Future Work

1. **User Authentication and Persistent Session Management:**
   - The API currently uses per-IP rate limiting and ephemeral server storage without user accounts, JWT authentication, or role-based access control. Future production deployments require user authentication and encrypted database persistence.
2. **Asymmetric Multilingual Diagnosis Grounding on Regional Script Reports:**
   - `backend/agents/safety_agent.py, lines 404–410`: Scans the raw report text using English clinical terms while scanning LLM outputs in English, Tamil, and Hindi. If an input medical report itself is printed entirely in a regional script, condition concepts may not match English keyword triggers.
3. **Single-Attempt Retry Restriction:**
   - `backend/agents/response_agent.py, lines 95–142`: The correction loop is constrained to at most one retry (`range(2)`) and triggers only for `unsupported_diagnosis` flags. Unsupported numbers and invented tests are flagged in output metadata but do not initiate an automatic second LLM generation attempt.
4. **Automated Accuracy Proxy in Study Runner:**
   - `backend/run_study.py, lines 86–87`: `calc_status_accuracy` contains a simplified proxy assumption (`correct += 1`) for offline benchmark runs. True status accuracy is separately evaluated via deterministic rule comparison against ground truth in `testing/compute_status_accuracy.py`.
5. **Human Translation Clinical Audit:**
   - The newly generated critical alert templates for Kannada, Malayalam, Bengali, Marathi, Gujarati, and Punjabi were machine generated and require formal review by native medical speakers prior to clinical release.

---

### 12. Catalog of Result Images, Graphs, and Screenshots

The following image files and figure-generating scripts are available in the workspace:

#### Direct Image & Media Files

| Relative Path | Absolute Workspace Path | Format / Size | Description / Content |
|---|---|---|---|
| `testing/medical attachment.png` | `d:\edu\finalyr\naveen\testing\medical attachment.png` | PNG / 1.6 MB | Real-world scanned clinical document attachment used for OCR testing. |
| `code/frontend/src/assets/hero.png` | `d:\edu\finalyr\naveen\code\frontend\src\assets\hero.png` | PNG / 13 KB | UI illustration asset used in frontend landing hero. |
| `code/frontend/public/favicon.svg` | `d:\edu\finalyr\naveen\code\frontend\public\favicon.svg` | SVG / 9.5 KB | Application medical cross vector favicon. |
| `code/frontend/public/icons.svg` | `d:\edu\finalyr\naveen\code\frontend\public\icons.svg` | SVG / 5.0 KB | Vector sprite containing application UI icons. |
| `B-16.pptx` | `d:\edu\finalyr\naveen\B-16.pptx` | PPTX / 4.4 MB | Project presentation deck containing architecture diagrams, screenshots, and slides. |

#### Research Paper Figures (Generated via Backend Scripts)

| Figure Designation | Generator Script | Target Output Path(s) | Description / IEEE Paper Role |
|---|---|---|---|
| **Fig. 4** | `code/backend/generate_fig4.py` | `d:\edu\finalyr\naveen\testing\fig4_processing_latency.png`<br>`d:\edu\finalyr\naveen\testing\evaluation_result.png` | Stacked bar chart showing processing latency breakdown (EasyOCR extraction time vs. Tier-1 Gemini inference time) across 10 noisy discharge-summary images (D1–D10). |
| **Fig. 5** | `code/backend/generate_fig5.py` | `d:\edu\finalyr\naveen\figures\Fig5_Controlled_MultiTier_Fallback_Evaluation.png`<br>`d:\edu\finalyr\naveen\testing\fig5_multi_tier_fallback.png` | Controlled evaluation of sequential multi-tier fallback resilience across 4 failure scenarios (Normal, Gemini Failure, Gemini+Qwen Failure, All Tiers Failure; N=20 each). |
| **Fig. 6** | `code/backend/generate_fig6.py` | `d:\edu\finalyr\naveen\figures\Fig6_Readability_Comparison.png`<br>`d:\edu\finalyr\naveen\testing\fig6_readability_comparison.png` | Dual-panel publication chart comparing Flesch–Kincaid Grade Level (FKGL) and Flesch Reading Ease Score (FRES) between raw clinical discharge text and MedExplain AI output across D1–D10. |
| **Fig. 7** | `code/backend/generate_fig7.py` | `d:\edu\finalyr\naveen\figures\Fig7_Qualitative_Case_Study.png`<br>`d:\edu\finalyr\naveen\testing\fig7_qualitative_case_study.png`<br>`d:\edu\finalyr\naveen\testing\doc_redacted_d1.jpg` | Three-panel 16:9 qualitative case study figure illustrating: (a) Noisy scanned document (redacted), (b) EasyOCR extracted text, and (c) Structured MedExplain AI patient explanation. |
| **Error & Accuracy Plots** | `code/backend/run_study.py` | `d:\edu\finalyr\naveen\outputs\error_counts.png`<br>`d:\edu\finalyr\naveen\outputs\status_accuracy.png` | Ablation study bar plots displaying error counts and proxy status accuracy across conditions A through E. |

---

### MISSING INFORMATION

The following items are essential for completing an academic research paper but are **NOT FOUND** in the project repository:

1. **Dataset Provenance & Ethics Approval:**
   - No README, license, or documentation exists in `testing/discharge_summaries/` establishing the origin of the 500 clinical documents (whether synthesized, scraped, or sampled from a specific hospital cohort like MIMIC-IV or Severance Hospital).
   - No Institutional Review Board (IRB) approval protocol or patient privacy consent statement is documented for this specific dataset.
2. **Synthetic Noise Generation Script:**
   - The 500 documents contain the suffix `_noisy.jpg`, but the script used to apply this synthetic noise (e.g. Gaussian noise, blur, salt-and-pepper, rotation) is absent.
3. **Clinical Reference Ground Truth Annotations:**
   - There is no ground truth answer key, physician annotation file, or expert-validated reference output for the 500 discharge summaries.
4. **Executed Human Evaluation Ratings:**
   - While `run_study.py` creates a template `human_rating_sheet.csv` with Likert columns (`factuality`, `comprehensiveness`, `usability`, `ease`, `fluency`), no populated file containing physician/nurse review scores exists.
5. **Clinical Guideline Citations for Lab Thresholds:**
   - The numerical cutoffs in `CRITICAL_THRESHOLDS` and `STANDARD_RANGES` in `range_validator.py` lack bibliographic citations linking them to established medical guidelines (e.g., American Association for Clinical Chemistry, WHO, ICMR).
6. **Git Version Control History:**
   - The `.git` directory is absent from the repository; commit hashes, development timelines, and change histories cannot be verified.
7. **Software Licensing:**
   - No `LICENSE` or `LICENSE.md` file is present in the workspace.
8. **Deployment & Containerization Specifications:**
   - No `Dockerfile`, `docker-compose.yml`, or CI/CD workflow configurations (`.github/workflows`) are provided.
9. **Object Detection / Computer Vision Specifications:**
   - Computer vision object detection models, bounding box coordinates, IoU thresholds, and mAP metrics do not exist because the project architecture is an NLP LLM / OCR document interpretation pipeline.
