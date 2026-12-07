# MedExplain AI Project Facts

## 1. Purpose, Accepted Inputs, and Output JSON Structure
**Purpose:** An AI-powered medical report interpreter designed to help patients understand their medical documents.
**Accepted inputs:**
- File types: `.pdf`, `.jpg`, `.jpeg`, `.png`
- Size limit: 20 MB (defined by `MAX_FILE_SIZE_MB` which defaults to 20, checked via `20 * 1024 * 1024` bytes).
**Output JSON structure:**
- `summary` (string)
- `medical_terms` (array of objects)
  - `term` (string)
  - `simple_explanation` (string)
  - `importance` (string)
- `test_results` (array of objects)
  - `parameter` (string)
  - `value` (string)
  - `normal_range` (string)
  - `status` (string)
  - `meaning` (string)
  - `llm_status` (string)
  - `status_source` (string)
  - `critical` (boolean)
  - `range_source` (string)
- `medicines` (array of objects)
  - `name` (string)
  - `purpose` (string)
- `recommendations` (array of strings)
- `doctor_questions` (array of strings)
- `emergency_signs` (array of strings)
- `mentioned_conditions` (array of strings)
- `disclaimer` (string)
- `safety_flags` (array of objects)
  - `type` (string)
  - `field` (string)
  - `detail` (string)
  - `concept` (string, optional)
  - `term` (string, optional)
- `hallucination_counts` (object)
  - `unsupported_numbers` (integer)
  - `invented_tests` (integer)
  - `unsupported_diagnoses` (integer)
- `retry_count` (integer)

## 2. Tech Stack with Exact Versions
**Backend (from `requirements.txt`):**
- fastapi>=0.115.0
- uvicorn[standard]>=0.30.0
- python-multipart>=0.0.9
- python-dotenv>=1.0.1
- google-genai>=1.0.0
- pymupdf>=1.25.0
- easyocr>=1.7.1
- Pillow>=10.3.0
- aiofiles>=23.2.1
- pydantic>=2.9.0
- httpx>=0.27.0
- groq>=0.9.0

**Frontend (from `package.json`):**
- axios: ^1.18.1
- lucide-react: ^1.25.0
- react: ^19.2.7
- react-dom: ^19.2.7
- react-hot-toast: ^2.6.0
- react-router-dom: ^7.18.1
- @types/react: ^19.2.17
- @types/react-dom: ^19.2.3
- @vitejs/plugin-react: ^6.0.3
- autoprefixer: ^10.5.4
- oxlint: ^1.71.0
- postcss: ^8.5.19
- tailwindcss: ^3.4.19
- vite: ^8.1.1

## 3. LLM Setup
**Exact model names:**
- `gemini-2.5-flash`
- `qwen/qwen3.6-27b`
- `openai/gpt-oss-120b`

**Parameters per model:**
- `gemini-2.5-flash`: `temperature=0.1`, `topP=0.95`, `maxOutputTokens=8192`, `responseMimeType="application/json"`
- `qwen/qwen3.6-27b` (analysis/vision OCR): `temperature=0.6` (0.1 for vision), `max_completion_tokens=4096` (2048 for vision), `top_p=0.95`, `reasoning_effort="default"`, `stream=True`
- `openai/gpt-oss-120b` (reasoning fallback): `temperature=1`, `max_completion_tokens=4096`, `top_p=1`, `reasoning_effort="medium"`, `stream=True`

**Fallback order:** 
Google Gemini 2.5 Flash → Groq (qwen/qwen3.6-27b) → Groq (openai/gpt-oss-120b).

**Retry logic:** 
If the `SafetyAgent` detects an `unsupported_diagnosis` flag on the first attempt (attempt 0), the `ResponseAgent` increments `retry_count` and retries the LLM call one more time with a `retry_instruction` appended, instructing the model not to mention the unsupported condition(s). 

## 4. Pipeline
Execution order mapped from `ResponseAgent` in `backend/agents/` and `backend/services/`:

1. **`parser_agent.py`** 
   - **Input:** Absolute file path to a PDF.
   - **Output:** Raw string of extracted text.
   - **Logic:** Extracts text from a PDF document page by page using `fitz` (PyMuPDF). If the extracted text has fewer than 50 characters, it considers the document a scanned PDF requiring OCR.
2. **`ocr_agent.py`** 
   - **Input:** Absolute file path to an image or scanned PDF.
   - **Output:** Raw string of OCR-extracted text.
   - **Logic:** If image, uses `easyocr` to extract text. If PDF, converts each page to an image first using `fitz` at 2x zoom, then runs OCR and concatenates.
3. **`simplification_agent.py`**
   - **Input:** Raw text from the Parser or OCR agent.
   - **Output:** Cleaned text string.
   - **Logic:** Removes non-printable characters, strips standalone page numbers, collapses multiple spaces and newlines, and truncates text to a maximum of 12,000 characters.
4. **`medical_entity_agent.py`**
   - **Input:** Cleaned text.
   - **Output:** `MedicalEntities` object containing detection flags and a short `context_hint` string.
   - **Logic:** Uses Regex patterns to detect lab values, medicine names, diagnoses, and common section headers. Generates a short context hint summarizing the document content to help the LLM.
5. **`gemini_service.py` / `groq_service.py`**
   - **Input:** Cleaned text, context hint, requested language, and optional retry instruction.
   - **Output:** Parsed JSON dictionary.
   - **Logic:** Injects inputs into the system prompt. Calls `gemini-2.5-flash`. If it fails (due to quota or error), falls back to `groq_service.py` invoking `qwen/qwen3.6-27b`. If that fails, falls back to `openai/gpt-oss-120b`. The response text is parsed into a JSON dictionary (handled by `json_utils.py`).
6. **`range_validator.py`**
   - **Input:** Parsed JSON dictionary and language.
   - **Output:** Mutated JSON dictionary.
   - **Logic:** Evaluates lab results against fixed rules and thresholds. Sets `status` (`Normal`, `Mildly Abnormal`, `Seriously Abnormal`), `status_source`, and `critical` flags, preserving the LLM's status in `llm_status`. If a critical result is found, appends an emergency alert to `emergency_signs`. 
7. **`safety_agent.py`**
   - **Input:** Range-validated JSON dictionary and cleaned original text.
   - **Output:** Final JSON dictionary with safety flags.
   - **Logic:** Ensures the mandatory disclaimer is present. Replaces the summary if hallucination phrases are detected. Clamps status values. Checks numeric grounding, fuzzy-matches test names, and checks diseases against predefined `CONDITION_CONCEPTS`. Appends `safety_flags` and `hallucination_counts` to the response.
8. **`file_service.py`** (Used at routing layer before pipeline)
   - **Input:** Uploaded file from the user request.
   - **Output:** Absolute path to saved temp file.
   - **Logic:** Validates file extension and size, saves it using `aiofiles`, and exposes a cleanup method to delete the temp file once processing finishes.

## 5. Safety Agent
**Checks and thresholds:**
- **Required fields check:** Ensures lists (`medical_terms`, `test_results`, etc.) are arrays. If missing, fills with `[]`.
- **Disclaimer check:** Overwrites the `disclaimer` field with a hardcoded standard legal disclaimer.
- **Hallucination phrase check:** Scans `summary` for phrases like "i think", "probably has", "suggests the patient should", etc.
  - *Failure outcome:* Replaces the summary with a safe fallback: "The AI detected uncertainty in its response. Please consult your doctor for a proper explanation."
- **Status clamp check:** Ensures the `status` and `llm_status` values in `test_results` are one of `Normal`, `Mildly Abnormal`, or `Seriously Abnormal`.
  - *Failure outcome:* Invalid status values are replaced with `"Normal"`.
- **Number grounding check:** Extracts numeric tokens from `summary`, `recommendations`, and `test_results` (value, range, meaning). Checks if they exist in the source report (ignores 1-10 numbering in arrays). 
  - *Failure outcome:* Appends an `unsupported_number` flag to `safety_flags` and increments `unsupported_numbers` count.
- **Test-name grounding check:** Verifies `test_results[].parameter` names appear in the source text (exact match, word subset, or fuzzy `difflib` ratio >= 0.8).
  - *Failure outcome:* The test is pruned (removed) from `test_results`. Appends an `invented_test` flag and increments `invented_tests` count.
- **Unsupported diagnosis check:** Scans all text fields for terms linked to 9 condition concepts (diabetes, heart disease, anemia, hypertension, kidney failure, cancer, infection, thyroid disorder, stroke) in English, Tamil, and Hindi. Checks if the English concept is found in the report text.
  - *Failure outcome:* Appends an `unsupported_diagnosis` flag and increments `unsupported_diagnoses` count. Triggers one LLM retry if detected on the first pass.

## 6. Range Validator
**Tests covered and critical thresholds:**
- `hemoglobin` / `haemoglobin`: `< 7.0` or `> 20.0`
- `platelet` / `platelets`: `< 50000.0` or `> 1000000.0`
- `wbc` / `white blood`: `< 2000.0` or `> 35000.0`
- `potassium`: `< 2.8` or `> 6.2`
- `sodium`: `< 120.0` or `> 160.0`
- `glucose` / `blood sugar`: `< 50.0` or `> 350.0`
- `creatinine`: `> 4.0` (no minimum)
- `calcium`: `< 6.5` or `> 13.0`
- `bilirubin`: `> 15.0` (no minimum)

**Standard fallback ranges:**
Used if the report omits a normal range:
- `hemoglobin` / `haemoglobin`: 12.0 - 17.5 g/dl
- `fasting glucose` / `fasting blood sugar` / `fbs`: 70.0 - 99.0 mg/dl
- `hba1c`: 4.0 - 5.6 %
- `total cholesterol`: < 200.0 mg/dl
- `ldl`: < 100.0 mg/dl
- `triglycerides`: < 150.0 mg/dl
- `hdl`: > 40.0 mg/dl
- `creatinine`: 0.6 - 1.3 mg/dl
- `sodium`: 135.0 - 145.0 mmol/l
- `potassium`: 3.5 - 5.0 mmol/l

**Other thresholds:** 
Values are marked `Seriously Abnormal` if `value >= high * 1.5` or `value <= low * 0.6`.

**Unit conversions:**
- Handles "lakh" multiplier (e.g., 2.4 lakh -> `240000.0`).
- Converts `cells/mm3` and `cells/mm` to `cells/cumm`.
- Converts `mmol/l` to `mg/dl` for glucose (multiplied by 18.0).
- Normalizes Indic numeral digits (Devanagari, Tamil, Bengali, etc.) to 0-9 ASCII.

**Status categories:** `Normal`, `Mildly Abnormal`, `Seriously Abnormal`.
**Age or gender handled?** NOT FOUND.

## 7. Prompts
**Full verbatim text of the system prompt and few-shot examples:**
```text
You are MedExplain AI, a highly accurate medical report interpreter designed to help patients understand their medical documents.

LANGUAGE INSTRUCTION – CRITICAL:
You MUST write ALL explanations, summaries, recommendations, questions, and disclaimers in {language}.
Only the JSON keys must remain in English. Every value/text field MUST be in {language}.
Test names, medicine names, numbers and units must be copied exactly as written in the report.

STRICT GROUNDING RULES – YOU MUST FOLLOW THESE WITHOUT EXCEPTION:
1. NEVER diagnose any condition. You are NOT a doctor.
2. Use ONLY information that is present in the report text below. Treat everything else as unknown.
3. Do not name any disease or condition anywhere in the output (summary, medical_terms, meaning, recommendations, doctor_questions) unless that exact condition is written in the report. This includes risk statements such as "high cholesterol raises heart disease risk". Only say a value is above or below the reference range and that the doctor can explain what it means.
4. emergency_signs must only repeat what the report itself says. Do not attach a remark such as "critical value reported" to a specific test unless the report names that test. If the report mentions no emergency signs, return an empty array [].
5. NEVER invent, round, convert or guess numbers. Copy every value and unit exactly as written.
6. Every test in "test_results" MUST appear in the report. Do NOT add tests that are missing from it.
7. If the report does not give a normal range, write "Not mentioned in report" for normal_range. Do NOT fill it in from your own knowledge. Decide the status only from the range or the High/Low flag printed in the report.
8. If a medicine, dose or instruction is not written in the report, do NOT mention it.
9. If a section has nothing in the report (no medicines, no emergency signs), return an empty array [].
10. Add a key "mentioned_conditions": an array of English names of every disease or condition named anywhere in the output (empty array [] if none).
11. If you are unsure about something, leave it out. Leaving it out is better than guessing.
12. Use simple, clear language that a patient with no medical background can understand.
13. Always include the disclaimer that this is for educational purposes only, not medical advice.
14. All text values in the JSON response MUST be written in {language}. Only the JSON keys and items in "mentioned_conditions" must be in English.

YOUR TASKS:
- Summarize the report in 2–4 simple sentences (in {language}).
- Explain every medical term found in the report in plain language (in {language}).
- For every lab/test result, state the value, normal range, whether it is Normal / Mildly Abnormal / Seriously Abnormal, and what it means for the patient (in {language}).
  MEANING FIELD RULE: Say ONLY whether the value is above, below, or within the reference range, and that the doctor can explain what it means. Do NOT describe organ function, causes, risks, or consequences (e.g. do NOT write "kidneys may not be filtering well", "can affect the heart"). Do NOT use severity words such as significantly, slightly, very, markedly, or their equivalents in any language.
- For "importance" of each medical term: write ONE short general sentence on what the test measures. Do NOT state what the patient's value means for any organ, risk, or health outcome.
- List all medicines mentioned in the report and explain their purpose simply (in {language}).
  MEDICINE PURPOSE RULE: Write ONE short general sentence on what the medicine is commonly used for. Do NOT name the condition it treats unless the report itself names that condition.
- Provide general health recommendations based ONLY on the report content (in {language}).
- Suggest 5–8 important questions the patient should ask their doctor at the next visit (in {language}).
- List emergency warning signs ONLY if the report itself explicitly states emergency signs. Do not attach a remark such as "critical value reported" to a specific test unless the report names that test. If none exist, return an empty array [].
- List every disease or condition named anywhere in the output in "mentioned_conditions" as English names (empty array [] if none).

OUTPUT FORMAT:
Return ONLY a valid JSON object. No markdown, no extra text, no code fences. Use exactly this structure:

{{
  "summary": "A plain-language summary of the report in 2-4 sentences. (in {language})",
  "medical_terms": [
    {{
      "term": "Medical term as it appears in the report",
      "simple_explanation": "What it means in plain language (in {language})",
      "importance": "One short general sentence on what this test measures – no patient-specific interpretation (in {language})"
    }}
  ],
  "test_results": [
    {{
      "parameter": "Name of the test or measurement",
      "value": "Patient's actual value with units",
      "normal_range": "Expected normal range with units, or 'Not mentioned in report'",
      "status": "Normal | Mildly Abnormal | Seriously Abnormal",
      "meaning": "Only whether the value is above/below/within the range, and that the doctor can explain what it means (in {language})"
    }}
  ],
  "medicines": [
    {{
      "name": "Medicine name",
      "purpose": "One short general sentence on what this medicine is commonly used for (in {language})"
    }}
  ],
  "recommendations": [
    "Recommendation 1 based strictly on the report (in {language})",
    "Recommendation 2 based strictly on the report (in {language})"
  ],
  "doctor_questions": [
    "Question 1 the patient should ask their doctor (in {language})",
    "Question 2 the patient should ask their doctor (in {language})"
  ],
  "emergency_signs": [
    "Warning sign 1 that requires immediate medical attention (in {language})"
  ],
  "mentioned_conditions": [
    "English name of disease or condition named anywhere in the output (empty array if none)"
  ],
  "disclaimer": "This report explanation is generated by AI for educational purposes only. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult your qualified healthcare provider regarding any medical conditions or before making any health decisions. (in {language})"
}}

EXAMPLES OF CORRECT BEHAVIOUR (study the behaviour, do not copy the wording):

--- EXAMPLE 1 ---
REPORT TEXT:
Complete Blood Count
Hemoglobin: 9.8 g/dL (Ref: 13.0 - 17.0) LOW
WBC Count: 7,200 cells/cumm (Ref: 4,000 - 11,000)
Platelet Count: 2.4 lakh/cumm (Ref: 1.5 - 4.1)

CORRECT OUTPUT:
{
  "summary": "This is a blood count report. Your haemoglobin is below the reference range. Your white blood cells and platelets are within the reference ranges.",
  "medical_terms": [
    {"term": "Hemoglobin", "simple_explanation": "A protein in red blood cells that carries oxygen around the body.", "importance": "This test measures the level of haemoglobin in your blood."}
  ],
  "test_results": [
    {"parameter": "Hemoglobin", "value": "9.8 g/dL", "normal_range": "13.0 - 17.0 g/dL", "status": "Mildly Abnormal", "meaning": "Your value is below the reference range. Your doctor can explain what this means for you."},
    {"parameter": "WBC Count", "value": "7,200 cells/cumm", "normal_range": "4,000 - 11,000 cells/cumm", "status": "Normal", "meaning": "This value is within the reference range."},
    {"parameter": "Platelet Count", "value": "2.4 lakh/cumm", "normal_range": "1.5 - 4.1 lakh/cumm", "status": "Normal", "meaning": "This value is within the reference range."}
  ],
  "medicines": [],
  "recommendations": ["Share this report with your doctor and ask about the haemoglobin value."],
  "doctor_questions": ["What could be causing my haemoglobin to be below the reference range?"],
  "emergency_signs": [],
  "mentioned_conditions": [],
  "disclaimer": "This report explanation is generated by AI for educational purposes only. It is NOT a substitute for professional medical advice."
}
(Notice: the word "anemia" is NOT used because the report never says it. No organ descriptions or consequences in "meaning" – only range status. "importance" only says what the test measures. "mentioned_conditions" is empty.)

--- EXAMPLE 2 ---
REPORT TEXT:
Fasting Blood Sugar: 112 mg/dL
Tab. Metformin 500 mg twice daily

CORRECT OUTPUT:
{
  "summary": "This report shows your fasting blood sugar value and one medicine you have been prescribed.",
  "medical_terms": [
    {"term": "Fasting Blood Sugar", "simple_explanation": "The sugar level in your blood after not eating for several hours.", "importance": "This test measures your blood sugar level after fasting."}
  ],
  "test_results": [
    {"parameter": "Fasting Blood Sugar", "value": "112 mg/dL", "normal_range": "Not mentioned in report", "status": "Normal", "meaning": "The report does not give a reference range. Please ask your doctor how to read this value."}
  ],
  "medicines": [
    {"name": "Metformin 500 mg", "purpose": "Metformin is a medicine commonly used to help control blood sugar levels."}
  ],
  "recommendations": ["Take your medicine exactly as your doctor prescribed."],
  "doctor_questions": ["What is the right fasting sugar range for me?"],
  "emergency_signs": [],
  "mentioned_conditions": [],
  "disclaimer": "This report explanation is generated by AI for educational purposes only. It is NOT a substitute for professional medical advice."
}
(Notice: the normal range is "Not mentioned in report" because the report did not print one. "Diabetes" is NOT written because the report never says it. Medicine purpose does NOT name any condition. "importance" only says what the test measures. "mentioned_conditions" is empty.)

--- END OF EXAMPLES ---
```

## 8. Languages
**List in the frontend:** 
English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi.

**Safety or alert functions coverage:**
- Range Validator (Critical Alerts): Covers English, Tamil, Hindi, Telugu.
- Safety Agent (Diagnosis Grounding checks): Covers English, Tamil, Hindi.

## 9. Frontend
**Pages:**
- `LandingPage.jsx`: Displays the marketing description, app features, and a button to get started.
- `UploadPage.jsx`: Displays a drag-and-drop file uploader area, loading spinner during file processing, and a progress bar.
- `ResultsPage.jsx`: Displays the resulting structured data using multiple card components after successful analysis.

**Components:**
- `DisclaimerBanner.jsx`: Displays the AI medical disclaimer.
- `DoctorQuestionsCard.jsx`: Displays a list of recommended questions to ask a doctor.
- `EmergencySignsCard.jsx`: Displays any detected emergency warning signs.
- `FileUploader.jsx`: Provides the drag-and-drop zone and file input for uploading documents.
- `LanguageSelector.jsx`: Displays a dropdown with flags for selecting the translation language.
- `LoadingSpinner.jsx`: Displays a loading animation.
- `MedicalTermsCard.jsx`: Displays an accordion list of medical terms and their plain-English explanations.
- `MedicinesCard.jsx`: Displays the list of medicines and their purposes.
- `Navbar.jsx`: Displays the application navigation bar.
- `ProgressBar.jsx`: Displays upload progression visually.
- `RecommendationsCard.jsx`: Displays general health recommendations based on the report.
- `ReportPreview.jsx`: Displays a preview thumbnail, filename, and size of the uploaded document.
- `SummaryCard.jsx`: Displays the AI-generated report summary.
- `TestResultsTable.jsx`: Displays a color-coded table of test parameters, actual values, normal ranges, statuses, and meanings.

## 10. Evaluation Scripts
- **`evaluate_fallback.py`:**
  - **Measures:** The success/recovery rates across 4 scenarios (Tier-1 Gemini, Tier-2 Qwen, Tier-3 GPT-OSS, and Complete Failure) for the multi-tier fallback pipeline over multiple iterations.
  - **Dataset used:** Hardcoded `SAMPLE_REPORT` string directly within the script (file count: 1).
  - **Actual values in its output files:** NOT FOUND (the script runs dynamically and produces no pre-existing output files in the directory).

- **`evaluate_readability.py`:**
  - **Measures:** Text readability comparing the original clinical text against the MedExplain AI output using Flesch-Kincaid Grade Level (FKGL) and Flesch Reading Ease Score (FRES).
  - **Dataset used:** `discharge_summaries` folder (file count: 10).
  - **Actual values in its output files:** NOT FOUND (the script runs dynamically and produces no pre-existing output files in the directory).

- **`evaluate_results.py`:**
  - **Measures:** End-to-end pipeline processing time, specifically benchmarking OCR extraction time (EasyOCR) vs LLM inference time (Gemini/Groq).
  - **Dataset used:** `discharge_summaries` folder (file count: 10).
  - **Actual values in its output files:** NOT FOUND (the script runs dynamically and produces no pre-existing output files in the directory).

## 11. Figures
- **`generate_fig4.py`:** Produces `fig4_processing_latency.png` (and `evaluation_result.png`). A stacked bar chart of EasyOCR extraction time vs Tier-1 Gemini Inference time for 10 document samples.
- **`generate_fig5.py`:** Produces `Fig5_Controlled_MultiTier_Fallback_Evaluation.png` (and `fig5_multi_tier_fallback.png`). A bar chart displaying the fallback success rates across 4 controlled tiers (Normal, Gemini Failure, Gemini+Qwen Failure, All Tiers Failure).
- **`generate_fig6.py`:** Produces `Fig6_Readability_Comparison.png` (and `fig6_readability_comparison.png`). A two-panel side-by-side bar chart comparing FKGL and FRES readability scores for original text vs AI text for 10 document samples.
- **`generate_fig7.py`:** Produces `Fig7_Qualitative_Case_Study.png` (and `fig7_qualitative_case_study.png`). A 3-panel figure demonstrating the system processing a document (panel a: redacted scanned document image, panel b: OCR-extracted text, panel c: resulting MedExplain AI JSON explanation).
- **`generate_fig7_data.py`:** Produces `fig7_case_study.json`. Runs the actual pipeline on a single test document (`med_doc_discharge_summary_200001_noisy.jpg`) and dumps the raw OCR text, cleaned text, and final MedExplain AI output structure into the JSON.

## 12. Data Handling
- **Where files are saved:** Uploaded files are saved to a temporary directory configurable via `TEMP_DIR` environment variable, which defaults to `./temp_uploads`. They receive a unique UUID-based filename.
- **Deletion logic:** After processing completes or raises an exception, the `analyze.py` route invokes `cleanup_file(request.file_path)` within a `finally` block to silently remove the temporary file. 
- **De-identification code:** NOT FOUND.

## 13. Limitations Visible in Code
- **TODOs:** NOT FOUND.
- **Hardcoded values without cited sources:** 
  - `CRITICAL_THRESHOLDS` and `STANDARD_RANGES` dictionaries in `range_validator.py` use fixed clinical cutoff values and reference ranges with no sources cited.
- **Unhandled cases:**
  - Age and gender are not handled in the `range_validator.py` rules (ranges are static).
  - The `normalise_indic_digits` function only maps Indic zero characters, it doesn't robustly handle all Indic digits universally.
  - There is no automated de-identification logic inside the main agent execution path to strip Personal Identifiable Information (PII) before calling external APIs.
  - `range_validator.py` unit conversions are limited to glucose (`mmol/l` to `mg/dl`) and lakh multipliers, omitting many complex cross-unit conversions.
  - Condition concepts are restricted strictly to 9 manually hardcoded categories in the SafetyAgent's `CONDITION_CONCEPTS`.
  - Regional language parsing relies on strict dictionary hardcoding in the backend (Tamil, Hindi, Telugu only) for critical alerts, missing translation rules for the remaining 6 frontend languages.
