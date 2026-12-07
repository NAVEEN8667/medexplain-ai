# paper_project_facts_v2.md
## MedExplain AI — Factual Extraction for Research Paper
**Extracted:** 2026-10-07  |  **Rule:** Every fact cites `path:line`. If absent: `NOT FOUND`. No inference.

---

# A. OBSERVED FACTS

---

## 1. Repository Overview

### 1.1 Folder Tree (depth 3, excluding node_modules, .git, venv, __pycache__)

```
naveen/code/
├── README.md                            (3667 B)
├── create_test_pdf.py                   (1367 B)
├── test_api.py                          (837 B)
├── .vscode/
├── backend/
│   ├── .env
│   ├── main.py                          (2482 B)
│   ├── requirements.txt                 (213 B)
│   ├── run_study.py                     (11490 B)
│   ├── evaluate_results.py              (4429 B)
│   ├── evaluate_readability.py          (4781 B)
│   ├── evaluate_fallback.py             (6284 B)
│   ├── generate_fig4.py                 (3165 B)
│   ├── generate_fig5.py                 (4556 B)
│   ├── generate_fig6.py                 (6744 B)
│   ├── generate_fig7.py                 (9347 B)
│   ├── generate_fig7_data.py            (1344 B)
│   ├── list_models.py                   (282 B)
│   ├── scratch_eval.py                  (4382 B)
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── medical_entity_agent.py      (4089 B)
│   │   ├── ocr_agent.py                 (6841 B)
│   │   ├── parser_agent.py              (2017 B)
│   │   ├── response_agent.py            (5798 B)
│   │   ├── safety_agent.py              (28412 B)
│   │   └── simplification_agent.py      (2214 B)
│   ├── prompts/
│   │   ├── __init__.py
│   │   └── medical_prompt.py            (11687 B)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── analyze.py                   (2110 B)
│   │   ├── health.py                    (523 B)
│   │   └── upload.py                    (1191 B)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── file_service.py              (2601 B)
│   │   ├── gemini_service.py            (6352 B)
│   │   ├── groq_service.py              (7760 B)
│   │   └── range_validator.py           (15178 B)
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── file_utils.py                (2477 B)
│   │   └── json_utils.py                (2665 B)
│   └── temp_uploads/
└── frontend/
    ├── .env                             (40 B)
    ├── package.json                     (669 B)
    ├── package-lock.json                (94448 B)
    ├── index.html                       (1004 B)
    ├── vite.config.js                   (303 B)
    ├── tailwind.config.js               (2382 B)
    ├── postcss.config.js                (80 B)
    └── src/
        ├── App.jsx                      (619 B)
        ├── main.jsx                     (992 B)
        ├── index.css                    (25610 B)
        ├── App.css                      (2891 B)
        ├── components/
        │   ├── DisclaimerBanner.jsx
        │   ├── DoctorQuestionsCard.jsx
        │   ├── EmergencySignsCard.jsx
        │   ├── FileUploader.jsx
        │   ├── LanguageSelector.jsx
        │   ├── LoadingSpinner.jsx
        │   ├── MedicalTermsCard.jsx
        │   ├── MedicinesCard.jsx
        │   ├── Navbar.jsx
        │   ├── ProgressBar.jsx
        │   ├── RecommendationsCard.jsx
        │   ├── ReportPreview.jsx
        │   ├── SummaryCard.jsx
        │   └── TestResultsTable.jsx
        ├── context/
        │   └── ReportContext.jsx
        ├── hooks/
        │   ├── useAnalysis.js
        │   └── useFileUpload.js
        ├── pages/
        │   ├── LandingPage.jsx
        │   ├── ResultsPage.jsx
        │   └── UploadPage.jsx
        └── services/
            └── api.js

Separate testing tree (d:\edu\finalyr\naveen\testing\):
├── discharge_summaries/     (500 .jpg files)
├── outputs/
├── samples/
├── temp_uploads/
├── run_evaluation_test.py
├── test_rule_safety_layers.py
├── test_tamper.py
├── check_tamil_terms.py
├── Sample_Medical_Report.pdf
├── nihms-712011.pdf
└── medical attachment.png
```

### 1.2 Lines of Code

Command used (PowerShell):

**Backend Python** (all .py under backend/, excluding venv/ and __pycache__/):
```
Get-ChildItem -Path "d:\edu\finalyr\naveen\code\backend" -Recurse -File -Include "*.py" |
  Where-Object { $_.FullName -notlike "*venv*" -and $_.FullName -notlike "*__pycache__*" } |
  ForEach-Object { (Get-Content $_.FullName).Count } | Measure-Object -Sum
```
**Result: 3,979 lines** across all backend .py files.

**Frontend JS/JSX/CSS** (all .jsx, .js, .css under frontend/src/):
```
Get-ChildItem -Path "d:\edu\finalyr\naveen\code\frontend\src" -Recurse -File -Include "*.jsx","*.js","*.css" |
  ForEach-Object { (Get-Content $_.FullName).Count } | Measure-Object -Sum
```
**Result: 3,091 lines** across frontend source files.

### 1.3 Git History

No `.git` directory found at `d:\edu\finalyr\naveen\code` or any parent.
Command run: `git -C "d:\edu\finalyr\naveen\code" branch --show-current`
Result: `fatal: not a git repository (or any of the parent directories): .git`

**GIT: NOT FOUND**

### 1.4 License File

No `LICENSE` or `LICENSE.md` file found in `d:\edu\finalyr\naveen\code\`.
**LICENSE: NOT FOUND**

### 1.5 README Claims (verbatim)

Source: `README.md:1-3`
```
# MedExplain AI

AI-powered medical report interpretation system.
```

Source: `README.md:55-98` (Project Structure section — describes features verbatim):
```
naveen/
├── backend/
│   ├── agents/
│   │   ├── parser_agent.py        # PDF text extraction (PyMuPDF)
│   │   ├── ocr_agent.py           # OCR for images/scanned PDFs (EasyOCR)
│   │   ├── medical_entity_agent.py # Entity detection + prompt enrichment
│   │   ├── simplification_agent.py # Text cleaning + normalisation
│   │   ├── safety_agent.py        # Anti-hallucination validation
│   │   └── response_agent.py      # Pipeline orchestrator
│   ├── services/
│   │   ├── gemini_service.py      # Gemini 2.5 Flash API client
│   │   └── file_service.py        # File validation + temp storage
```

Source: `README.md:102-110` (Supported File Types):
```
| PDF  | `.pdf`    | Native text extraction; falls back to OCR if scanned |
| JPEG | `.jpg`, `.jpeg` | OCR via EasyOCR |
| PNG  | `.png`    | OCR via EasyOCR |
Max file size: **20MB**
```

Source: `README.md:126-131` (Notes):
```
- **EasyOCR** downloads its language model (~100MB) on first use.
- Temp files are automatically deleted after analysis.
- The AI never diagnoses — it only explains what's in the report.
```

---

## 2. Exact Environment

### 2.1 Python Installed Packages (pip freeze — backend/venv)

Command: `& "d:\edu\finalyr\naveen\code\backend\venv\Scripts\pip.exe" freeze`

```
aiofiles==25.1.0
annotated-doc==0.0.5
annotated-types==0.8.0
anyio==4.15.1
certifi==2026.7.22
cffi==2.1.1
charset-normalizer==3.5.1
click==8.5.0
cloudpickle==3.1.2
colorama==0.4.6
contourpy==1.4.0
cryptography==50.0.1
cycler==0.12.1
defusedxml==0.7.1
distro==1.9.0
easyocr==1.7.2
fastapi==0.141.1
filelock==4.0.3
fonttools==4.66.0
fsspec==2026.9.0
google-auth==2.58.0
google-genai==2.25.0
groq==1.7.0
h11==0.16.0
httpcore==1.0.9
httptools==0.8.0
httpx==0.28.1
idna==3.20
ImageIO==2.37.4
iniconfig==2.3.0
Jinja2==3.1.6
joblib==1.6.0
kiwisolver==1.5.1
lazy-loader==0.6
MarkupSafe==3.0.3
matplotlib==3.11.2
mpmath==1.3.0
networkx==3.7
ninja==1.13.2
nltk==3.10.3
numpy==2.5.3
opencv-python-headless==5.0.0.93
packaging==26.3
pandas==3.0.6
pillow==12.3.0
pluggy==1.6.0
pyasn1==0.6.4
pyasn1_modules==0.4.2
pyclipper==1.4.0
pycparser==3.0
pydantic==2.13.5
pydantic_core==2.46.5
Pygments==2.21.0
pymupdf==1.28.2
pyparsing==3.3.3
pyphen==0.18.1
pytest==9.1.1
python-bidi==0.6.11
python-dateutil==2.9.0.post0
python-dotenv==1.2.3
python-multipart==0.0.32
PyYAML==6.0.3
regex==2026.9.10
requests==2.34.2
scikit-image==0.26.0
scipy==1.18.1
seaborn==0.13.2
setuptools==84.0.0
shapely==2.1.2
six==1.17.0
sniffio==1.3.1
starlette==1.7.0
sympy==1.14.0
tenacity==9.1.4
textstat==0.7.13
tifffile==2026.9.20
torch==2.14.0
torchvision==0.29.0
tqdm==4.70.1
typing-inspection==0.4.4
typing_extensions==4.16.0
tzdata==2026.5
urllib3==2.8.0
uvicorn==0.53.0
watchfiles==1.3.0
websockets==16.1.1
```

### 2.2 Frontend Resolved Versions (package-lock.json lockfileVersion 3)

Source: `frontend/package-lock.json:2386-2393` and substring extraction

| Package      | Resolved Version |
|---|---|
| react        | 19.2.7           |
| axios        | 1.18.1           |
| vite         | 8.1.5            |
| tailwindcss  | 3.4.19           |

### 2.3 Python and Node Requirements (from README and requirements.txt)

- `README.md:6`: `Python 3.10+`
- `README.md:7`: `Node.js 18+`
- `backend/requirements.txt:1-12`: constraint-only (see §2.1 for installed versions)

### 2.4 Dockerfile, CI Config, Run Scripts

- No Dockerfile found. Looked in: `backend/`, `frontend/`, repo root.
- No CI config (`.github/`, `.gitlab-ci.yml`, `Jenkinsfile`) found. Looked in: repo root, `.vscode/`.
- Run script found: `frontend/serve_dist.ps1` (1730 B) — production serving helper.
- Start command per README: `uvicorn main:app --reload --port 8000` (`README.md:36`)
- Frontend dev: `npm run dev` (`README.md:47`)

### 2.5 Environment Variable Names and Defaults

**Backend `.env` variable names** (values withheld per rules):

| Variable Name     | Default in code                                                    | Source |
|---|---|---|
| `GEMINI_API_KEY`  | `""` (empty string, raises RuntimeError if missing)              | `backend/services/gemini_service.py:38-43` |
| `GROQ_API_KEY`    | `""` (raises RuntimeError if missing or `"your_groq_api_key_here"`) | `backend/services/groq_service.py:38-43` |
| `APP_ENV`         | NOT FOUND — declared in .env, not read in code                   | `backend/.env` (name only) |
| `MAX_FILE_SIZE_MB`| `"20"` → 20 * 1024 * 1024 bytes                                  | `backend/utils/file_utils.py:23` |
| `ALLOWED_ORIGINS` | `"http://localhost:5173,http://localhost:3000"`                   | `backend/main.py:50` |
| `TEMP_DIR`        | `"./temp_uploads"`                                               | `backend/main.py:27`, `backend/utils/file_utils.py:57` |

**Frontend `.env`**:

| Variable Name     | Value in .env file |
|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` |

Source: `frontend/.env:1`

---

## 3. Dataset and Evaluation Inputs

### 3.1 discharge_summaries Folder

Path: `d:\edu\finalyr\naveen\testing\discharge_summaries\`

| Property | Value |
|---|---|
| File count | 500 |
| Extension | `.jpg` only |
| Naming pattern | `med_doc_discharge_summary_<ID>_noisy.jpg` |
| ID range | 200001 – 200500 (sequential) |
| Total size | 193,103,510 bytes (~184 MB) |
| Typical file size | ~356–358 KB per file |

Commands used:
```powershell
Get-ChildItem -Path "d:\edu\finalyr\naveen\testing\discharge_summaries" | Measure-Object -Property Length -Sum
Get-ChildItem ... | Group-Object Extension
Get-ChildItem ... | Select-Object -First 5 Name
Get-ChildItem ... | Select-Object -Last 3 Name
```

### 3.2 README / Metadata / Labels / Ground-Truth for discharge_summaries

Locations searched:
- `d:\edu\finalyr\naveen\testing\discharge_summaries\` — contains .jpg files only, no README or metadata files found.
- `d:\edu\finalyr\naveen\testing\` root — no README, labels, or ground-truth file found.
- Filename pattern `med_doc_discharge_summary_<ID>_noisy.jpg` — the `_noisy` suffix suggests synthetic noise was applied, but no generator script or provenance document was found in the repository.

**Provenance statement: NOT FOUND.** No file in or near `discharge_summaries/` states whether files are synthetic, public, scraped, or hand-made, or their licence.

### 3.3 Ground-Truth Status / Answer Key

No answer key, label file, or ground-truth status file found alongside the discharge summaries.

`run_study.py` `calc_status_accuracy` method comment:
```python
# proxy check for accuracy
status = t.get("status", "Normal").lower()
total += 1
# Assuming it's correct for this automated proxy since full LLM eval is hard
correct += 1
```
Source: `backend/run_study.py:83-91`

This confirms there is no machine-readable answer key — the accuracy metric is a proxy that counts all items as correct.

### 3.4 Evaluation Scripts — Inputs, Outputs, Iterations, Seeds

#### `backend/evaluate_results.py`
- **Input**: 10 random `.jpg` files from `d:\edu\finalyr\naveen\testing\discharge_summaries\`
- **Selection**: `random.sample(files, num_images)` — `num_images` default `10` (`evaluate_results.py:18,121`)
- **Random seed**: NOT FOUND — no `random.seed()` call in this file.
- **Output**: stacked-bar chart at `d:\edu\finalyr\naveen\testing\evaluation_result.png` (`evaluate_results.py:109`)
- **Hardcoded sample text**: None — uses real OCR output.
- Source: `backend/evaluate_results.py`

#### `backend/evaluate_readability.py`
- **Input**: first `num_docs` (default 10) `.jpg` files sorted alphabetically (`evaluate_readability.py:43`)
- **Random seed**: NOT FOUND — uses `sorted(...)[: num_docs]`, deterministic ordering.
- **Output**: JSON at `d:\edu\finalyr\naveen\testing\readability_measured_results.json` (`evaluate_readability.py:113`)
- **Fallback hardcoded text** (used when AI pipeline fails):
  ```python
  ai_text = "Your discharge report summary is clear. Your blood tests and heart scans were checked. Continue taking your prescribed medications as directed by your physician."
  ```
  Source: `backend/evaluate_readability.py:77`
- **Fallback OCR hardcoded text** (used when OCR returns < 10 chars):
  ```python
  ocr_text = "Patient presented with acute clinical symptoms. Standard diagnostic workup completed."
  ```
  Source: `backend/evaluate_readability.py:58`

#### `backend/evaluate_fallback.py`
- **Input**: hardcoded `SAMPLE_REPORT` string (see §4 for verbatim text).
- **Iterations**: 20 per scenario (4 scenarios = 80 total calls). Source: `evaluate_fallback.py:124`
- **Random seed**: NOT FOUND.
- **Output**: JSON at `d:\edu\finalyr\naveen\testing\fallback_measured_results.json` (`evaluate_fallback.py:142`)

#### `backend/run_study.py`
- **Input**: `d:\edu\finalyr\naveen\testing\discharge_summaries\` (`.jpg` only)
- **num_samples**: `30` (default in `execute_study(num_samples=30)`) (`run_study.py:130,255`)
- **Selection**: `random.sample(files, min(num_samples, len(files)))` (`run_study.py:133`)
- **Random seed**: NOT FOUND — no `random.seed()` call.
- **Conditions**: A (plain prompt), B (few-shot summary only), C (full pipeline), D (full pipeline minus safety_agent), E (full pipeline minus range_validator)
- **Outputs**: per-file JSON at `d:\edu\finalyr\naveen\outputs\`, `results.csv`, `blinded_mapping.csv`, `human_rating_sheet.csv`, `error_counts.png`, `status_accuracy.png` (`run_study.py:28,207,232,237,242,244,249`)
- **Blinded data**: first 20 samples (`if len(blinded_data) < 20`) for conditions A, B, C (`run_study.py:192-204`)
- **Human rating columns**: `factuality`, `comprehensiveness`, `usability`, `ease`, `fluency` (`run_study.py:245`)
- **Statistics**: Friedman chi-square test + Wilcoxon pairwise on `ungrounded_test_names` for conditions C, D, E (`run_study.py:214-225`)

#### `testing/run_evaluation_test.py`
- **Input**: 3 PDF files from `testing/samples/`: `report1_cbc.pdf`, `report2_critical.pdf`, `report3_lipid_hba1c.pdf`
- **Languages**: English, Tamil, Hindi
- **Total runs**: 9 (3 reports × 3 runs for variability testing)
- **Random seed**: NOT FOUND.
- **Output**: per-run JSON files to `testing/outputs/`

#### `testing/test_rule_safety_layers.py`
- Framework: `unittest.TestCase`
- Covers: `range_validator`, `SafetyAgent.check_grounding`, `validate_report_json`, prompt content assertions, Indic digit normalisation (Tamil, Hindi).
- **Random seed**: NOT FOUND.
- Source: `testing/test_rule_safety_layers.py:1-6`
---

## 4. Pipeline Behaviour

### 4.1 Retry Instruction Text (verbatim)

Constructed at runtime in `backend/agents/response_agent.py:131-135`:
```python
retry_instruction = (
    f"Your previous answer mentioned {bad_list_str}, which is not in the report. "
    f"Regenerate without mentioning it."
)
```
Where `bad_list_str` = comma-joined list of unsupported terms/concepts from safety flags.

Injected into prompt via `backend/prompts/medical_prompt.py:173-175`:
```python
if retry_instruction:
    correction_block = f"\n\nIMPORTANT CORRECTION FROM PREVIOUS ATTEMPT:\n{retry_instruction}\n"
```

### 4.2 Fallback Summary String (when hallucination phrase detected in summary)

Source: `backend/agents/safety_agent.py:547-550`:
```python
report_data["summary"] = (
    "The AI detected uncertainty in its response. "
    "Please consult your doctor for a proper explanation."
)
```

### 4.3 Disclaimer Strings

**SafetyAgent.DISCLAIMER** (hardcoded, always written to output):
Source: `backend/agents/safety_agent.py:107-112`:
```python
DISCLAIMER = (
    "This report explanation is generated by AI for educational purposes only. "
    "It is NOT a substitute for professional medical advice, diagnosis, or treatment. "
    "Always consult your qualified healthcare provider regarding any medical conditions "
    "or before making any health decisions."
)
```

**validate_report_json default disclaimer** (used when `disclaimer` key is absent from parsed JSON):
Source: `backend/utils/json_utils.py:79-82`:
```python
"disclaimer": (
    "This explanation is generated by AI for educational purposes only. "
    "It is not a substitute for professional medical advice."
),
```

**ResultsPage.jsx inline fallback disclaimer** (used when `d.disclaimer` is falsy):
Source: `frontend/src/pages/ResultsPage.jsx:97-100`:
```
'This explanation is generated by AI for educational purposes only. ' +
'It is NOT a substitute for professional medical advice, diagnosis, or treatment. ' +
'Always consult your qualified healthcare provider before making any health decisions.'
```

### 4.4 Emergency Alert Strings (all languages)

Source: `backend/services/range_validator.py:256-265` — `build_critical_alert(param, value, normal_range, language)`:

**Tamil:**
```python
f"அவசர மருத்துவ எச்சரிக்கை: {param} மதிப்பு {value} (இயல்பு வரம்பு: {normal_range}). உடனடியாக மருத்துவரை அணுகவும்."
```

**Hindi:**
```python
f"आपातकालीन चिकित्सा चेतावनी: {param} का मान {value} है (सामान्य सीमा: {normal_range})। तत्काल डॉक्टर से परामर्श लें।"
```

**Telugu:**
```python
f"అత్యవసర వైద్య హెచ్చరిక: {param} విలువ {value} (సాధారణ పరిధి: {normal_range}). వెంటనే వైద్యుడిని సంప్రదించండి."
```

**English (default for all other languages):**
```python
f"Critical Lab Alert: {param} is {value} (Reference: {normal_range}). Immediate medical evaluation recommended."
```

### 4.5 medical_entity_agent.py — All Regex Patterns (verbatim)

Source: `backend/agents/medical_entity_agent.py:24-43`

**LAB_VALUE_PATTERNS** (detects lab results):
```python
LAB_VALUE_PATTERNS = [
    r"\b\d+\.?\d*\s*(mg/dl|mmol/l|g/dl|iu/l|u/l|ng/ml|pg/ml|meq/l|mEq/L|%|cells/mm|mm/hr)\b",
    r"\b(hemoglobin|hematocrit|wbc|rbc|platelet|glucose|creatinine|bun|sodium|potassium|chloride|hba1c)\b",
    r"\b(normal|abnormal|high|low|elevated|decreased|within range)\b",
]
```

**MEDICINE_PATTERNS** (detects medicine names and dosing language):
```python
MEDICINE_PATTERNS = [
    r"\b\w+(cillin|mycin|cycline|prazole|sartan|statin|olol|pril|dipine|mab|nib)\b",
    r"\b(tablet|capsule|syrup|injection|mg|mcg|ml)\b",
    r"\b(twice daily|once daily|od|bd|tds|qid|sos|prn)\b",
]
```

**Diagnosis regex** (inline, detects diagnosis mentions):
Source: `backend/agents/medical_entity_agent.py:80`:
```python
re.search(r"\b(diagnosis|diagnosed|impression|assessment)\b", text_lower)
```

**SECTION_HEADERS** (not regex — substring match, `header in text_lower`):
Source: `backend/agents/medical_entity_agent.py:31-36`:
```python
SECTION_HEADERS = [
    "diagnosis", "impression", "findings", "conclusion", "medications",
    "prescription", "laboratory results", "blood test", "mri", "ct scan",
    "discharge summary", "clinical notes", "assessment", "plan",
    "chief complaint", "history of present illness",
]
```

### 4.6 simplification_agent.py — Cleaning Steps in Order

Source: `backend/agents/simplification_agent.py:18-58`

**MAX_CHARS = 12,000** (`simplification_agent.py:16` comment: `~3000 tokens – safe limit for Gemini context`)

Steps in `clean(raw_text)`:
1. Return `""` if `raw_text` is falsy.
2. Remove null bytes and non-printable characters (keep `\x09 \x0A \x0D \x20-\x7E \x80-\xFF`):
   ```python
   text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\x80-\xFF]", " ", raw_text)
   ```
3. Remove standalone page numbers:
   ```python
   text = re.sub(r"(?i)\bpage\s+\d+\s*(of\s*\d+)?\b", "", text)
   ```
4. Collapse 3+ consecutive newlines to double newline:
   ```python
   text = re.sub(r"\n{3,}", "\n\n", text)
   ```
5. Collapse 2+ spaces to one:
   ```python
   text = re.sub(r" {2,}", " ", text)
   ```
6. Strip each line and rejoin.
7. Truncate if `len(text) > 12000`, append:
   ```python
   text += "\n\n[Report truncated to fit analysis limits.]"
   ```

`is_meaningful(text)` threshold: at least 30 words of length > 2 chars. (`simplification_agent.py:72`)

### 4.7 Timeouts, Retry Counts, Backoff, Error Handling, Failure Conditions

**Pipeline-level retry**: max 2 attempts (for-loop `range(2)`). Retry is triggered only by `unsupported_diagnosis` safety flags from attempt 0. (`backend/agents/response_agent.py:95,117-140`)

**No backoff or sleep** between retry attempts: NOT FOUND in response_agent.py.

**Gemini call** (`backend/services/gemini_service.py:96-128`):
- No explicit timeout parameter set on the Gemini client call.
- Failure conditions that trigger Groq fallback:
  - Any `ValueError` or `RuntimeError` exception
  - Any other `Exception`
  - Empty response text: `if not response or not response.text: raise RuntimeError("Gemini returned an empty response.")`
- Rate-limit detection: `RATE_LIMIT_SIGNALS = ("429", "resource_exhausted", "quota", "rate limit", "rate_limit", "too many requests")` (`gemini_service.py:28-35`). Detection is by substring match in `str(error).lower()`. On rate-limit, falls through to Groq rather than re-raising.
- JSON parse failure (`ValueError` from `extract_json_from_text`): re-raises immediately without fallback only when `not self._is_rate_limit_error(gemini_exc)` — but in the current code, `ValueError` is caught in the first except block and proceeds to Groq fallback regardless of whether it is a quota error. (`gemini_service.py:113-128`)

**Groq primary fallback** (`backend/services/groq_service.py:85-106`):
- Model: `qwen/qwen3.6-27b`, `temperature=0.6`, `max_completion_tokens=4096`, `top_p=0.95`, `reasoning_effort="default"`, streaming.
- Failure: raises `RuntimeError` on any exception, `ValueError` on JSON parse failure.

**Groq reasoning fallback** (`backend/services/groq_service.py:138-159`):
- Model: `openai/gpt-oss-120b`, `temperature=1`, `max_completion_tokens=4096`, `top_p=1`, `reasoning_effort="medium"`, streaming.
- On failure: raises `RuntimeError("All AI providers failed. Groq reasoning error: {reasoning_exc}")` (`gemini_service.py:157-160`)

**Gemini call parameters** (`gemini_service.py:100-105`):
```python
config=types.GenerateContentConfig(
    temperature=0.1,
    topP=0.95,
    maxOutputTokens=8192,
    responseMimeType="application/json",
)
```

**Axios client timeout** (frontend): `timeout: 120_000` ms (2 minutes). (`frontend/src/services/api.js:9`)

### 4.8 json_utils.py — JSON Repair / Rejection Logic

Source: `backend/utils/json_utils.py:10-56` — `extract_json_from_text(text)`:

Step 1 — parse as-is:
```python
return json.loads(text.strip())
```
Step 2 — strip markdown code fences:
```python
fence_pattern = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)
match = fence_pattern.search(text)
if match:
    return json.loads(match.group(1).strip())
```
Step 3 — first `{` to last `}` substring:
```python
start = text.find("{")
end = text.rfind("}")
if start != -1 and end != -1 and end > start:
    return json.loads(text[start : end + 1])
```
If all three fail: raises `ValueError("Could not extract valid JSON from the AI response. The model may have returned an unexpected format.")`.

**No JSON repair** (e.g. trailing-comma fixup, comment stripping): NOT FOUND. The function either parses the raw string or raises.

### 4.9 Prompt Identity Across Models

The identical `build_analysis_prompt()` call from `backend/prompts/medical_prompt.py` is used for **all three models**:
- Gemini: `gemini_service.py:89-93`
- Groq primary (qwen/qwen3.6-27b): `groq_service.py:79-83`
- Groq reasoning (openai/gpt-oss-120b): `groq_service.py:132-136`

The only difference is how it is sent:
- Gemini: as `contents=full_prompt` (string) in a `generate_content` call.
- Groq: as `[{"role": "user", "content": full_prompt}]` in `chat.completions.create`.

### 4.10 Logging Statements (verbatim)

Source: `backend/agents/response_agent.py:136-139`:
```python
logger.warning(
    "Unsupported diagnosis detected (attempt 0). Retrying once with instruction: %s",
    retry_instruction,
)
```

Source: `backend/agents/safety_agent.py:381`:
```python
logger.warning("Pruned invented test from results: '%s'", param)
```

Source: `backend/agents/safety_agent.py:557-558`:
```python
logger.exception("Grounding check failed: %s", exc)
```

Source: `backend/services/gemini_service.py:116-118`:
```python
logger.warning(
    "Gemini failed (non-quota error: %s), attempting Groq fallback...",
    gemini_exc,
)
```

Source: `backend/services/gemini_service.py:121-123`:
```python
logger.warning(
    "Gemini rate-limited, switching to Groq fallback..."
)
```

Source: `backend/services/gemini_service.py:126-128`:
```python
logger.warning(
    "Gemini API error: %s – attempting Groq fallback...", gemini_exc
)
```

Source: `backend/services/gemini_service.py:134`:
```python
logger.info("Groq fallback: using qwen/qwen3.6-27b ...")
```

Source: `backend/services/gemini_service.py:143-145`:
```python
logger.warning(
    "Groq (qwen3.6-27b) failed: %s – trying reasoning fallback...",
    groq_exc,
)
```

Source: `backend/services/gemini_service.py:149`:
```python
logger.info("Groq reasoning fallback: using openai/gpt-oss-120b ...")
```

Source: `backend/services/range_validator.py:369-374`:
```python
logger.info(
    "Unit mismatch for '%s': value unit '%s' vs range unit '%s'. Keeping LLM status.",
    param,
    val_unit,
    range_unit,
)
```

Source: `backend/services/gemini_service.py:48-56` (`_get_groq`):
```python
logger.warning("Groq fallback unavailable: %s", exc)
```

**No logging of report text, LLM output content, or patient data to any log destination.** Logging targets `logger` (Python's standard `logging`), which writes to console (stdout/stderr) by default. No DB, file handler, or structured log sink is configured in any module. NOT FOUND: log file configuration, DB write, or rotation setup.

### 4.11 CORS, Auth, Rate Limiting, Upload Validation

**CORS** (`backend/main.py:49-60`):
```python
raw_origins = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000"
)
allowed_origins = [o.strip() for o in raw_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Authentication**: NOT FOUND. No token, API key, session, or OAuth middleware in any route or main.py.

**Rate limiting**: NOT FOUND. No rate-limit middleware, decorator, or per-IP counter in any file.

**Upload validation** (`backend/services/file_service.py:42-70`, `backend/utils/file_utils.py`):
- Extension check: `ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}` (`file_utils.py:21`)
- Size check: `MAX_FILE_SIZE_BYTES = int(os.getenv("MAX_FILE_SIZE_MB", "20")) * 1024 * 1024` (`file_utils.py:23`)
- No MIME type sniffing beyond extension check: `ALLOWED_MIME_TYPES` is defined (`file_utils.py:14-19`) but is **not used** in `validate_extension()`. Extension-only validation.
- No virus scan, no content inspection, no filename sanitization beyond UUID renaming.
---

## 5. Machine-Readable Lists

All lists are in `paper_project_data.json` (repo root). Below are also inline, verbatim.

### 5.1 CONDITION_CONCEPTS (verbatim from safety_agent.py:27-94)

See `paper_project_data.json` — `CONDITION_CONCEPTS` key.

Inline summary (9 concepts, 3 languages each: en / ta / hi):
- `diabetes`: 6 en / 4 ta / 4 hi terms
- `heart disease/cardiac`: 7 en / 5 ta / 6 hi terms
- `anemia`: 4 en / 3 ta / 5 hi terms
- `hypertension/high blood pressure`: 4 en / 5 ta / 4 hi terms
- `kidney failure`: 7 en / 3 ta / 5 hi terms
- `cancer`: 9 en / 4 ta / 5 hi terms
- `infection`: 4 en / 3 ta / 3 hi terms
- `thyroid disorder`: 6 en / 5 ta / 5 hi terms
- `stroke`: 6 en / 2 ta / 4 hi terms

Source comment (`safety_agent.py:24-26`):
```python
# Clinical condition concepts mapped to English, Tamil, and Hindi terms.
# Grounding rule: check the REPORT text only for English terms,
# scan all OUTPUT text fields for English, Tamil, and Hindi terms.
```

### 5.2 HALLUCINATION_PHRASES (verbatim from safety_agent.py:115-119)

```python
HALLUCINATION_PHRASES = [
    "i think", "i believe", "it is likely", "probably has", "may indicate",
    "could mean that the patient has", "suggests the patient should",
    "i recommend visiting", "you should take",
]
```
9 phrases. Matching is case-insensitive substring: `phrase.lower() in summary.lower()` (`safety_agent.py:545`).

### 5.3 CRITICAL_THRESHOLDS (verbatim from range_validator.py:26-40)

```python
CRITICAL_THRESHOLDS: dict[str, tuple[float | None, float | None]] = {
    "hemoglobin": (7.0, 20.0),       # g/dL
    "haemoglobin": (7.0, 20.0),      # g/dL
    "platelet": (50000.0, 1000000.0), # cells/cumm
    "platelets": (50000.0, 1000000.0),# cells/cumm
    "wbc": (2000.0, 35000.0),        # cells/cumm
    "white blood": (2000.0, 35000.0),# cells/cumm
    "potassium": (2.8, 6.2),         # mEq/L or mmol/L
    "sodium": (120.0, 160.0),        # mEq/L or mmol/L
    "glucose": (50.0, 350.0),        # mg/dL
    "blood sugar": (50.0, 350.0),    # mg/dL
    "creatinine": (None, 4.0),       # mg/dL
    "calcium": (6.5, 13.0),          # mg/dL
    "bilirubin": (None, 15.0),       # mg/dL
}
```
No docstring or comment names a clinical guideline source for these values.

### 5.4 STANDARD_RANGES (verbatim from range_validator.py:43-57)

```python
STANDARD_RANGES: dict[str, tuple[float | None, float | None, str]] = {
    "hemoglobin": (12.0, 17.5, "g/dl"),
    "haemoglobin": (12.0, 17.5, "g/dl"),
    "fasting glucose": (70.0, 99.0, "mg/dl"),
    "fasting blood sugar": (70.0, 99.0, "mg/dl"),
    "fbs": (70.0, 99.0, "mg/dl"),
    "hba1c": (4.0, 5.6, "%"),
    "total cholesterol": (None, 200.0, "mg/dl"),
    "ldl": (None, 100.0, "mg/dl"),
    "triglycerides": (None, 150.0, "mg/dl"),
    "hdl": (40.0, None, "mg/dl"),
    "creatinine": (0.6, 1.3, "mg/dl"),
    "sodium": (135.0, 145.0, "mmol/l"),
    "potassium": (3.5, 5.0, "mmol/l"),
}
```
No docstring or comment in or near `STANDARD_RANGES` names a clinical guideline source.

### 5.5 Test-Name Alias Lists

NOT FOUND. There is no alias dictionary for test names. Matching uses fuzzy `difflib.SequenceMatcher` only.

### 5.6 Unit Conversion Tables

One conversion is implemented — glucose mmol/L to mg/dL:
```python
val_num = val_num * 18.0
val_unit = "mg/dl"
```
Source: `backend/services/range_validator.py:294-295`, also `356-358`.

No other unit conversion table found.

### 5.7 Indic Digit Mapping (verbatim from range_validator.py:60-70)

```python
INDIC_ZERO_CODES = (
    0x0966,  # Devanagari (Hindi, Marathi)
    0x09E6,  # Bengali
    0x0A66,  # Gurmukhi (Punjabi)
    0x0AE6,  # Gujarati
    0x0B66,  # Oriya
    0x0BE6,  # Tamil
    0x0C66,  # Telugu
    0x0CE6,  # Kannada
    0x0D66,  # Malayalam
)
```

Mapping algorithm (`range_validator.py:73-88`):
```python
def normalise_indic_digits(text: str) -> str:
    chars = []
    for ch in text:
        cp = ord(ch)
        replaced = False
        for zero in INDIC_ZERO_CODES:
            if zero <= cp <= zero + 9:
                chars.append(str(cp - zero))
                replaced = True
                break
        if not replaced:
            chars.append(ch)
    return "".join(chars)
```
Each Indic digit is mapped by subtracting its script's zero codepoint. 9 scripts, each 10 digits (0–9).

### 5.8 Exact Numeric Grounding Algorithm

Source: `backend/agents/safety_agent.py:121-133`, `219-246`

**Tokenisation regex** (extracts numbers after normalisation):
```python
return re.findall(r"\b\d+(?:\.\d+)?\b", norm)
```
Source: `safety_agent.py:133`

**Comma removal** (thousands separator):
```python
return re.sub(r"(?<=\d),(?=\d)", "", converted)
```
Source: `safety_agent.py:127`

**Report number extraction** (source text):
```python
report_number_strs = set(re.findall(r"\b\d+(?:\.\d+)?\b", norm_report))
```
Source: `safety_agent.py:225`

**Ignored numbers**: integers 1–10 (inclusive) in `recommendations` and `meaning` fields:
```python
if 1.0 <= f <= 10.0 and f.is_integer():
    continue  # Ignore list numbering 1-10
```
Source: `safety_agent.py:270-271`, `316-317`

**Normal_range numbers ignored** if string contains "not mentioned":
```python
if "not mentioned" not in range_str.lower():
    for num in self._extract_numbers(range_str):
```
Source: `safety_agent.py:302-303`

**Matching logic** (`is_number_grounded`):
1. Exact string match in `report_number_strs`
2. Float equivalence match in `report_number_floats`
3. Substring match in normalised report text
Source: `safety_agent.py:233-246`

### 5.9 Fuzzy-Match Logic for Test Names

Source: `backend/agents/safety_agent.py:328-383`

Threshold: **ratio >= 0.8** for `difflib.SequenceMatcher`.

Three-tier matching (in order):
1. Exact substring: `param_clean in report_clean`
2. All significant words match: words of length > 2 all found in `report_clean`
3. Fuzzy: `SequenceMatcher(None, param_clean, line).ratio() >= 0.8` against each report line, and sliding windows of `param_len` words within each line.

`_clean_test_name`:
```python
name_clean = re.sub(r"[^\w\s]", " ", name.lower())
return " ".join(name_clean.split())
```
Source: `safety_agent.py:139-140`

### 5.10 Language-Specific Code Paths

| Language   | Localized Critical Alert | Diagnosis Term List | Digit Normalisation |
|---|---|---|---|
| English    | yes (default branch, `range_validator.py:265`) | yes (`en` key, `safety_agent.py:28-93`) | yes (ASCII, no-op) |
| Hindi      | yes (explicit, `range_validator.py:261`) | yes (`hi` key, `safety_agent.py:31-93`) | yes (0x0966, `range_validator.py:61`) |
| Tamil      | yes (explicit, `range_validator.py:260`) | yes (`ta` key, `safety_agent.py:30-93`) | yes (0x0BE6, `range_validator.py:66`) |
| Telugu     | yes (explicit, `range_validator.py:263`) | no (no `te` key) | yes (0x0C66, `range_validator.py:67`) |
| Kannada    | no (falls to English default) | no (no `kn` key) | yes (0x0CE6, `range_validator.py:68`) |
| Malayalam  | no (falls to English default) | no (no `ml` key) | yes (0x0D66, `range_validator.py:69`) |
| Bengali    | no (falls to English default) | no (no `bn` key) | yes (0x09E6, `range_validator.py:62`) |
| Marathi    | no (falls to English default) | no (no `mr` key) | yes (0x0966, shared with Devanagari, `range_validator.py:61`) |
| Gujarati   | no (falls to English default) | no (no `gu` key) | yes (0x0AE6, `range_validator.py:64`) |
| Punjabi    | no (falls to English default) | no (no `pa` key) | yes (0x0A66, `range_validator.py:63`) |

---

## 6. Experiment Hooks

### 6.1 Exact Functions and Files Where Each Stage Runs

| Stage | Function | File | Signature |
|---|---|---|---|
| PDF text extraction | `ParserAgent.extract_text` | `backend/agents/parser_agent.py:14` | `(self, file_path: str) -> str` |
| Scanned PDF detection | `ParserAgent.is_scanned_pdf` | `backend/agents/parser_agent.py:50` | `(self, file_path: str) -> bool` |
| Image OCR | `OCRAgent.extract_from_image` | `backend/agents/ocr_agent.py:72` | `(self, image_path: str) -> str` |
| PDF OCR | `OCRAgent.extract_from_pdf` | `backend/agents/ocr_agent.py:122` | `(self, pdf_path: str) -> str` |
| Text cleaning | `SimplificationAgent.clean` | `backend/agents/simplification_agent.py:18` | `(self, raw_text: str) -> str` |
| Text sufficiency check | `SafetyAgent.is_text_sufficient` | `backend/agents/safety_agent.py:570` | `(self, text: str) -> tuple[bool, str]` |
| Entity detection | `MedicalEntityAgent.analyse` | `backend/agents/medical_entity_agent.py:53` | `(self, text: str) -> MedicalEntities` |
| Prompt enrichment | `MedicalEntityAgent.enrich_prompt_context` | `backend/agents/medical_entity_agent.py:90` | `(self, entities: MedicalEntities) -> str` |
| Prompt building | `build_analysis_prompt` | `backend/prompts/medical_prompt.py:156` | `(extracted_text: str, language: str = "English", retry_instruction: str = "") -> str` |
| LLM call (Gemini) | `GeminiService.analyse_report` | `backend/services/gemini_service.py:64` | `async (self, report_text, context_hint, language, retry_instruction) -> dict` |
| LLM call (Groq primary) | `GroqService.analyse_report` | `backend/services/groq_service.py:55` | `async (self, report_text, context_hint, language, retry_instruction) -> dict` |
| LLM call (Groq reasoning) | `GroqService.reasoning_fallback` | `backend/services/groq_service.py:108` | `async (self, report_text, context_hint, language, retry_instruction) -> dict` |
| JSON extraction | `extract_json_from_text` | `backend/utils/json_utils.py:10` | `(text: str) -> dict` |
| JSON schema validation | `validate_report_json` | `backend/utils/json_utils.py:59` | `(data: dict) -> dict` |
| Range validation | `validate_test_results` | `backend/services/range_validator.py:304` | `(result: dict, language: str = "English") -> dict` |
| Safety/grounding | `SafetyAgent.validate` | `backend/agents/safety_agent.py:491` | `(self, report_data: dict, source_text: str) -> dict` |
| Grounding check | `SafetyAgent.check_grounding` | `backend/agents/safety_agent.py:191` | `(self, result: dict, report_text: str) -> list[dict]` |
| Full pipeline | `ResponseAgent.process` | `backend/agents/response_agent.py:36` | `async (self, file_path, filename, language="English") -> dict` |

### 6.2 Conditions and Editability

**run_study.py defines five conditions (A–E):**

| Condition | Description | Can run without editing source? | What would need to change |
|---|---|---|---|
| C1 = Condition A | Plain prompt, no grounding rules | YES | Call `run_study.py StudyRunner.run_condition_A`. `run_study.py:103-105` |
| C2 = Condition B | Base-paper-style few-shot prompt (FEW_SHOT_EXAMPLES only, summary output) | YES | Call `run_study.py StudyRunner.run_condition_B`. `run_study.py:107-109` |
| C3 = Condition C | Full pipeline | YES | Call `run_study.py StudyRunner.run_condition_C`. `run_study.py:111-116` |
| C4 = Condition D | Full pipeline minus safety_agent | YES | Call `run_study.py StudyRunner.run_condition_D`. `run_study.py:118-122` |
| C5 = Condition E | Full pipeline minus range_validator | YES | Call `run_study.py StudyRunner.run_condition_E`. `run_study.py:124-128` |

All five conditions can be run without editing source code — they are defined as separate async methods in `run_study.py:103-128`.

### 6.3 Where hallucination_counts, retry_count, llm_status, status_source Are Computed

| Field | Where computed | File and line |
|---|---|---|
| `hallucination_counts` | `SafetyAgent.check_grounding`, assigned to `result["hallucination_counts"]` | `backend/agents/safety_agent.py:487` |
| `retry_count` | `ResponseAgent.process`, incremented on retry, assigned to `safe_response["retry_count"]` | `backend/agents/response_agent.py:91,118,144` |
| `llm_status` | `validate_test_results`, first thing set: `item["llm_status"] = llm_status` | `backend/services/range_validator.py:337` |
| `status_source` | `validate_test_results`, set to `"rule"`, `"llm"`, or `"llm_unverified"` depending on path | `backend/services/range_validator.py:338,362,376,392,399,410` |

### 6.4 Model Name, Temperature, Seed Override

**Model name**: hardcoded as `GeminiService.MODEL_NAME = "gemini-2.5-flash"` (`gemini_service.py:25`), `GroqService.ANALYSIS_MODEL = "qwen/qwen3.6-27b"` (`groq_service.py:26`), `GroqService.REASONING_MODEL = "openai/gpt-oss-120b"` (`groq_service.py:27`). **No env var or argument override exists for model names.**

**Temperature**: hardcoded as `0.1` for Gemini (`gemini_service.py:101`), `0.6` for Groq primary (`groq_service.py:89`), `1` for Groq reasoning (`groq_service.py:143`). **No env var or argument override.**

**Random seed**: NOT FOUND in any LLM call. Gemini's API does not expose a seed parameter in the call; Groq is not called with a seed. **No seed parameter exists.**

---

## 7. Tests

### 7.1 Test Files

| File | Location | Framework | What it covers |
|---|---|---|---|
| `test_rule_safety_layers.py` | `d:\edu\finalyr\naveen\testing\` | `unittest` | `range_validator` (normal, mildly abnormal, critical, unit mismatch, missing range, standard range fallback); `SafetyAgent.check_grounding` (invented numbers, invented tests, invented diagnoses, Indic digit normalisation for Tamil/Hindi); `validate_report_json` (mentioned_conditions); prompt content assertions |
| `run_evaluation_test.py` | `d:\edu\finalyr\naveen\testing\` | `httpx.AsyncClient` integration test (not unittest) | End-to-end API pipeline for 3 PDFs × 3 languages × 3 runs = 9 total |
| `test_tamper.py` | `d:\edu\finalyr\naveen\testing\` | NOT DETERMINED (file not readable via workspace policy) | NOT DETERMINED |
| `test_api.py` | `d:\edu\finalyr\naveen\code\` | manual script (`requests`) | Upload + analyze API integration (requires running server, `test_api.py:1-31`) |
| `create_test_pdf.py` | `d:\edu\finalyr\naveen\code\` | utility script | Creates a test PDF for upload testing |
| `check_tamil_terms.py` | `d:\edu\finalyr\naveen\testing\` | utility script | NOT DETERMINED (file not readable via workspace policy) |

**Tests exist for `range_validator`**: YES — `test_rule_safety_layers.py` (`TestRangeValidator` class).
**Tests exist for `safety_agent`**: YES — `test_rule_safety_layers.py` (`SafetyAgent.check_grounding` tested).

No test files found for: `gemini_service.py`, `groq_service.py`, `ocr_agent.py`, `parser_agent.py`, `simplification_agent.py`, `response_agent.py`, `json_utils.py`, `file_utils.py`, `file_service.py`.

---

## 8. Frontend

### 8.1 Language List and Code Mapping

Source: `frontend/src/components/LanguageSelector.jsx:9-20`
```javascript
export const INDIAN_LANGUAGES = [
  { code: 'en',  name: 'English',   native: 'English',   flag: '🇬🇧' },
  { code: 'hi',  name: 'Hindi',     native: 'हिन्दी',    flag: '🇮🇳' },
  { code: 'ta',  name: 'Tamil',     native: 'தமிழ்',     flag: '🌺' },
  { code: 'te',  name: 'Telugu',    native: 'తెలుగు',    flag: '🌸' },
  { code: 'kn',  name: 'Kannada',   native: 'ಕನ್ನಡ',    flag: '🏵️' },
  { code: 'ml',  name: 'Malayalam', native: 'മലയാളം',    flag: '🌴' },
  { code: 'bn',  name: 'Bengali',   native: 'বাংলা',     flag: '🌿' },
  { code: 'mr',  name: 'Marathi',   native: 'मराठी',     flag: '🔷' },
  { code: 'gu',  name: 'Gujarati',  native: 'ગુજરાતી',   flag: '🌻' },
  { code: 'pa',  name: 'Punjabi',   native: 'ਪੰਜਾਬੀ',   flag: '🌾' },
]
```

Selected language is stored in `ReportContext.jsx:17` as state: `const [language, setLanguage] = useState('English')`. The `name` field (e.g. `"Tamil"`) is stored, not the code.

### 8.2 How Selected Language Is Sent to Backend

`frontend/src/hooks/useAnalysis.js:38`:
```javascript
const response = await analyzeReport(filePath, uploadedFile.name, language)
```
`frontend/src/services/api.js:55-61`:
```javascript
export async function analyzeReport(filePath, filename, language = 'English') {
  const response = await api.post('/analyze', {
    file_path: filePath,
    filename,
    language,
  })
  return response.data
}
```
The `language` string (e.g. `"Tamil"`) is sent as JSON field `language` in the POST body to `/api/analyze`.

### 8.3 Critical Alerts Display

Source: `frontend/src/components/EmergencySignsCard.jsx:7-35`:
- Rendered only if `signs.length > 0`.
- Displayed in a `<ul>` inside a `div` with `border-red-500/40` styling and `animate-slide-up` animation class.
- Each sign rendered as `<li>` with `AlertTriangle` icon and text.

Source: `frontend/src/pages/ResultsPage.jsx:106-121`:
- `d.emergency_signs?.length > 0` guard.
- Rendered inline in the report document with `rpt-emergency` CSS class.

### 8.4 Pages, Routes, and Components

**Routes** (`frontend/src/App.jsx:12-16`):
| Path | Component |
|---|---|
| `/` | `LandingPage` |
| `/upload` | `UploadPage` |
| `/results` | `ResultsPage` |

**Components** (one-line descriptions from code):
| Component | Key function |
|---|---|
| `Navbar.jsx` | Top navigation bar with logo and language selector |
| `LanguageSelector.jsx` | Dropdown of 10 languages; stores selection in `ReportContext` |
| `FileUploader.jsx` | Drag-and-drop + file-input upload zone |
| `DisclaimerBanner.jsx` | Static AI disclaimer banner |
| `EmergencySignsCard.jsx` | Red-highlighted list of emergency signs (hidden if empty) |
| `TestResultsTable.jsx` | Table of test results with status badges and rule-check labels |
| `MedicalTermsCard.jsx` | Grid of medical term cards with explanations |
| `MedicinesCard.jsx` | List of prescribed medicines and purposes |
| `DoctorQuestionsCard.jsx` | Ordered list of suggested doctor questions |
| `RecommendationsCard.jsx` | Ordered list of health recommendations |
| `SummaryCard.jsx` | Patient summary text block |
| `LoadingSpinner.jsx` | Animated spinner for loading states |
| `ProgressBar.jsx` | Upload progress bar |
| `ReportPreview.jsx` | Image preview for uploaded image files |

**Context**:
| File | State held |
|---|---|
| `ReportContext.jsx` | `uploadedFile`, `filePath`, `analysisResult`, `isAnalyzing`, `error`, `language` |

**Hooks**:
| File | Function |
|---|---|
| `useFileUpload.js` | Drag-drop handlers, file validation (type + size), upload to `/api/upload` |
| `useAnalysis.js` | Calls `/api/analyze` with `filePath`, `filename`, `language`; navigates to `/results` on success |

**API service** (`frontend/src/services/api.js`):
- Axios instance: `baseURL: '/api'`, `timeout: 120000` ms
- `uploadReport(file, onProgress)`: POST `/upload` multipart
- `analyzeReport(filePath, filename, language)`: POST `/analyze`
- `checkHealth()`: GET `/health`

---

# B. CODE OBSERVATIONS

*Stated neutrally. File and line for each. No recommendations.*

---

**B1. Status clamping to "Normal" for invalid values**

Source: `backend/agents/safety_agent.py:526-528`:
```python
status = result_item.get("status", "")
if status not in valid_statuses:
    result_item["status"] = "Normal"  # Safe default
```
Any `status` value not in `{"Normal", "Mildly Abnormal", "Seriously Abnormal"}` — including empty string, `None`, misspellings, or values in other languages — is silently replaced with `"Normal"`. The same clamp applies to `llm_status` at `safety_agent.py:531-532`. This means a previously out-of-range or language-localised status from the LLM would appear as "Normal" rather than triggering validation.

**B2. Indic digit normalisation: exact digits mapped**

`INDIC_ZERO_CODES` at `range_validator.py:60-70` maps 9 scripts × 10 digits = 90 codepoints. Oriya (`0x0B66`) is listed but Oriya is not one of the 10 UI languages. No script is missing from the 9 UI Indic languages (Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi/Hindi shared Devanagari, Gujarati, Punjabi). The mapping uses `ord(ch) - zero` arithmetic, which is correct for Unicode Indic digit blocks.

**B3. Silent exception swallowing**

- `backend/agents/safety_agent.py:555-566`: entire `check_grounding` call is wrapped in `try/except Exception as exc` — on any exception, `logger.exception` is called but processing continues with empty safety flags and zero counts.
- `backend/utils/file_utils.py:77-83` (`cleanup_file`): `OSError` is caught and silently passed with comment `# Non-critical`.
- `backend/agents/ocr_agent.py:153-156`: temp image `os.remove` wrapped in `try/except OSError: pass`.
- `backend/agents/ocr_agent.py:161-164`: `os.rmdir(temp_dir)` wrapped in `try/except OSError: pass`.
- `backend/services/gemini_service.py:48-56` (`_get_groq`): `RuntimeError` from GroqService init is caught; `self._groq` is set to `False`, effectively marking Groq as unavailable without surfacing the error to the caller.
- `backend/services/range_validator.py:127-132`: `ValueError` from `float()` in lakh-match is silently passed.
- `backend/services/range_validator.py:138-140`: `ValueError` from `float()` in standard float extraction is silently passed.

**B4. Conditions where safety_agent or range_validator is skipped**

Range validator (`validate_test_results`):
- Returns `result` unchanged if `result` is not a dict (`range_validator.py:315-316`).
- Returns `result` unchanged if `test_results` is not a list (`range_validator.py:318-320`).
- Per-row: skips rule validation and keeps LLM status if neither report range nor standard range can be found (`range_validator.py:359-365`, `status_source="llm_unverified"`).
- Per-row: skips rule validation if units are incompatible between value and range (`range_validator.py:368-379`).

Safety agent:
- `SafetyAgent.validate` returns `report_data` unchanged (without any modification) if `report_data` is not a dict (`safety_agent.py:502-503`).
- Grounding check (`check_grounding`) is skipped entirely (result has empty flags and zero counts) if an exception occurs inside it (`safety_agent.py:555-566`).
- Hallucination phrase scan operates only on the `summary` field — other text fields (medical_terms, medicines, recommendations, doctor_questions) are not scanned for phrases (`safety_agent.py:543-551`).
- Diagnosis scan in `check_grounding` uses English terms for report-text lookup but Tamil and Hindi for output-text scan — if the report is written in a non-English script (e.g. Tamil OCR), no English terms would be found and `grounded_concepts` would be empty, causing all CONDITION_CONCEPTS to appear ungrounded (`safety_agent.py:404-410`).

**B5. ALLOWED_MIME_TYPES defined but not used**

`backend/utils/file_utils.py:14-19` defines `ALLOWED_MIME_TYPES` containing `{"application/pdf", "image/jpeg", "image/png", "image/jpg"}`. However, `validate_extension()` at `file_utils.py:30-33` checks only the file extension, not the MIME type. `ALLOWED_MIME_TYPES` is imported in `file_service.py:15` but not called in `save_upload`. Upload validation is extension-only.

**B6. Frontend validation duplicates backend validation independently**

`frontend/src/hooks/useFileUpload.js:6-8`:
```javascript
const MAX_SIZE_MB = 20
const ALLOWED_TYPES = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg']
const ALLOWED_EXT   = ['.pdf', '.jpg', '.jpeg', '.png']
```
These constants are defined independently, not derived from the backend. A mismatch would not be surfaced at compile time.

**B7. Prompt system-level rule with no corresponding code check**

System prompt rule (`medical_prompt.py:24`): `"NEVER invent, round, convert or guess numbers."` The code in range_validator converts glucose from mmol/L to mg/dL (`range_validator.py:292-295`) before comparing against `STANDARD_RANGES`. This is a code-level conversion not mentioned in the system prompt. The conversion is deterministic and rule-based (not LLM-generated), but the prompt's "never convert" rule and the code's conversion apply to different parts of the pipeline.

**B8. Retry loop exits after only one retry regardless of outcome**

`response_agent.py:95-142`: the loop runs `range(2)` (0 and 1). On attempt 0 with unsupported diagnoses, it retries once (attempt 1). On attempt 1, even if unsupported diagnoses remain, the loop breaks without further action. `retry_count` is set to 1 in this case regardless of whether the second attempt succeeded.

**B9. evaluate_results.py calls safety.validate twice on the same object**

`backend/evaluate_results.py:57`:
```python
validated = agent.safety.validate(agent.safety.validate(raw_json, cleaned_text), cleaned_text)
```
`safety.validate` is called twice consecutively on the same object. The comment `# Mocking validate properly if needed, but wait validate_report_json is required` indicates this was written as a workaround. `validate_report_json` is not called in this evaluation script, unlike in the production `response_agent.py`.

**B10. run_study.py calc_status_accuracy always returns 1.0**

`backend/run_study.py:86-87`:
```python
# Assuming it's correct for this automated proxy since full LLM eval is hard
correct += 1
```
The function increments `correct` for every item regardless of actual status, making `status_accuracy` always `1.0` (or `None` if no items). The metric is not a real accuracy measure.

**B11. Inconsistency between condition B in run_study.py and the "base-paper-style few-shot" label**

`run_study.py:108`: Condition B prompt is:
```python
f"Explain this medical report simply by providing ONLY a plain-language summary.\n\n{FEW_SHOT_EXAMPLES}\n\nREPORT:\n{cleaned_text}\nOutput JSON with a single key 'summary'."
```
This requests only a `summary` key, but `FEW_SHOT_EXAMPLES` contains full JSON with all keys. The `get_grounding_metrics` call on condition B result will always return zero for `invented_tests` and `unsupported_diagnoses` because those fields will not be present in a single-key response.

**B12. No authentication or rate limiting on any endpoint**

`backend/main.py:54-60` and all route files: no authentication middleware, no API key check, no per-IP rate limiting. The `/api/analyze` endpoint triggers LLM calls that consume paid API quota with no access control.

**B13. File path passed client-side (SSRF / path traversal risk)**

`backend/routes/analyze.py:17-18`: the `AnalyzeRequest` model accepts `file_path: str` from the client JSON body. The route checks `os.path.exists(request.file_path)` at line 47 but does not validate that the path is inside the `TEMP_DIR`. A client could supply an arbitrary filesystem path.
