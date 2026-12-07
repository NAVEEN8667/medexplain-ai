# DIAGNOSIS.md: Empirical Pipeline & Failure Audit

Based strictly on real experimental artifacts from the 30-document measurement run (`run.log`, `latency_readability.csv`, `testing/measured/ai/*.json`, and live API endpoints).

---

## 1. Gemini Failures (16 Documents Answered by `gpt-oss`)

From `run.log`, all 16 failovers from Gemini to Groq are recorded with exact timestamps, HTTP status codes, and error payloads.

### Summary Grouping of Failures
- **503 UNAVAILABLE (High Demand / Capacity Spike)**: **7 documents** (Docs 4, 7, 8, 12, 15, 17, 21)
- **429 RESOURCE_EXHAUSTED (Free Tier Daily Quota Exceeded)**: **9 documents** (Docs 22, 23, 24, 25, 26, 27, 28, 29, 30)
- **Timeouts / Connection Drop**: **0**
- **JSON Parse Failures**: **0**
- **Safety Blocks**: **0**

### Per-Document Breakdown

| # | Document Filename | Timestamp (UTC+5:30) | HTTP Status | Error Type / Message |
|---|---|---|---|---|
| **4** | `med_doc_discharge_summary_200380_noisy.jpg` | 2026-10-09 00:26:33,544 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **7** | `med_doc_discharge_summary_200115_noisy.jpg` | 2026-10-09 00:30:08,648 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **8** | `med_doc_discharge_summary_200072_noisy.jpg` | 2026-10-09 00:31:07,398 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **12** | `med_doc_discharge_summary_200457_noisy.jpg` | 2026-10-09 00:35:40,481 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **15** | `med_doc_discharge_summary_200303_noisy.jpg` | 2026-10-09 00:39:22,162 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **17** | `med_doc_discharge_summary_200017_noisy.jpg` | 2026-10-09 00:40:21,560 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **21** | `med_doc_discharge_summary_200120_noisy.jpg` | 2026-10-09 00:42:36,678 | `503` | `UNAVAILABLE`: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| **22** | `med_doc_discharge_summary_200259_noisy.jpg` | 2026-10-09 00:43:03,189 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17217s) |
| **23** | `med_doc_discharge_summary_200309_noisy.jpg` | 2026-10-09 00:43:30,870 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17189s) |
| **24** | `med_doc_discharge_summary_200014_noisy.jpg` | 2026-10-09 00:43:55,719 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17165s) |
| **25** | `med_doc_discharge_summary_200288_noisy.jpg` | 2026-10-09 00:44:27,852 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17132s) |
| **26** | `med_doc_discharge_summary_200102_noisy.jpg` | 2026-10-09 00:44:58,298 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17102s) |
| **27** | `med_doc_discharge_summary_200367_noisy.jpg` | 2026-10-09 00:45:33,898 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17066s) |
| **28** | `med_doc_discharge_summary_200333_noisy.jpg` | 2026-10-09 00:46:13,383 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17027s) |
| **29** | `med_doc_discharge_summary_200360_noisy.jpg` | 2026-10-09 00:46:35,396 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 17005s) |
| **30** | `med_doc_discharge_summary_200215_noisy.jpg` | 2026-10-09 00:47:50,895 | `429` | `RESOURCE_EXHAUSTED`: "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash" (retryDelay: 16929s) |

### Live Probe Verification (`testing/measured/probe_gemini.py`)
Ran `probe_gemini.py` sending a minimal request (`"Hello, reply with 'OK'"`):
```
ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details... Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash\nPlease retry in 4h37m17.998770688s.', 'status': 'RESOURCE_EXHAUSTED'}}
```

---

## 2. Qwen Failure & Available Groq Models

### Exact Error Response from `run.log`
```
Groq (qwen3.6-27b) API error: Error code: 404 - {'error': {'message': 'The model `qwen/qwen3.6-27b` does not exist or you do not have access to it.', 'type': 'invalid_request_error', 'code': 'model_not_found'}}
```

### Groq Models List Endpoint Query (`client.models.list()`)
Querying the Groq API endpoint with `GROQ_API_KEY` from `backend/.env` returns the following available model IDs:

#### Available Qwen Model IDs on Groq
- `qwen/qwen3.8-27b` *(Configured code requested non-existent `qwen/qwen3.6-27b`)*

#### Available GPT-OSS Model IDs on Groq
- `openai/gpt-oss-120b` *(Configured in code; answered all Tier-3 fallback requests)*
- `openai/gpt-oss-20b`
- `openai/gpt-oss-safeguard-20b`

#### Other Models Available on Groq Account
- `allam-2-7b`
- `canopylabs/orpheus-arabic-saudi`
- `canopylabs/orpheus-v1-english`
- `meta-llama/llama-prompt-guard-2-22m`
- `meta-llama/llama-prompt-guard-2-86m`
- `whisper-large-v3`
- `whisper-large-v3-turbo`

---

## 3. Per-Tier Metrics Breakdown (`latency_readability.csv`)

### Tier 1: Gemini (`gemini-2.5-flash`, $n = 14$)

| Metric | Mean | SD | Median | Min | Max |
|---|---|---|---|---|---|
| **`llm_s`** | 16.64 | 3.21 | 16.61 | 11.88 | 22.29 |
| **`fkgl_ai`** | 10.01 | 0.78 | 9.96 | 9.12 | 12.13 |
| **`fres_ai`** | 45.51 | 5.25 | 46.36 | 31.33 | 51.30 |
| **`fkgl_orig`** (Baseline) | 13.34 | 0.60 | 13.16 | 12.59 | 14.53 |
| **`fres_orig`** (Baseline) | 23.29 | 3.60 | 23.12 | 18.08 | 32.60 |
| **`ocr_s`** | 37.27 | 18.73 | 50.93 | 14.93 | 56.05 |
| **`total_s`** | 53.91 | 20.44 | 65.77 | 27.81 | 76.00 |

### Tier 3: GPT-OSS (`openai/gpt-oss-120b`, $n = 16$)

| Metric | Mean | SD | Median | Min | Max |
|---|---|---|---|---|---|
| **`llm_s`** | 13.13 | 5.37 | 12.52 | 5.63 | 23.71 |
| **`fkgl_ai`** | 9.51 | 0.66 | 9.62 | 8.31 | 10.51 |
| **`fres_ai`** | 48.99 | 4.53 | 47.78 | 42.87 | 57.33 |
| **`fkgl_orig`** (Baseline) | 13.25 | 0.85 | 13.19 | 11.73 | 14.68 |
| **`fres_orig`** (Baseline) | 25.19 | 4.97 | 23.99 | 18.60 | 34.43 |
| **`ocr_s`** | 28.56 | 17.89 | 16.45 | 13.90 | 54.12 |
| **`total_s`** | 41.70 | 18.00 | 33.72 | 19.54 | 71.42 |

### Subset Baseline Comparability
- Baseline FKGL: Gemini subset mean **13.34** ($\pm 0.60$) vs GPT-OSS subset mean **13.25** ($\pm 0.85$), absolute difference = **0.09 grade level**.
- Baseline FRES: Gemini subset mean **23.29** ($\pm 3.60$) vs GPT-OSS subset mean **25.19** ($\pm 4.97$), absolute difference = **1.90 points**.

---

## 4. Wilcoxon Signed-Rank Test Evaluation

- **SciPy Version**: `1.18.1`
- **Default Method Used in `measure_real.py`**: `stats.wilcoxon(..., method='auto')`

### Difference Inspection
- **FKGL Differences** ($N = 30$):
  - Zero differences: **0** (all 30 pairs showed improvement: $FKGL_{\text{orig}} > FKGL_{\text{ai}}$)
  - Tied non-zero differences: **1 pair** ($|13.15 - 10.15| = 3.00$ and $|13.36 - 10.36| = 3.00$)
  - Because a tie existed and $N = 30 > 25$, SciPy `auto` selected the asymptotic normal approximation (`approx`).
- **FRES Differences** ($N = 30$):
  - Zero differences: **0** (all 30 pairs showed improvement: $FRES_{\text{ai}} > FRES_{\text{orig}}$)
  - Tied non-zero differences: **0**
  - Because no ties existed, SciPy `auto` selected the exact distribution (`exact`).

### Recomputed Test Results

| Test | Method Mode | Statistic ($W$) | $p$-value |
|---|---|---|---|
| **FKGL** | `auto` (asymptotic approx due to tie) | $0.0$ | $1.7333066441991056 \times 10^{-6}$ |
| **FKGL** | `exact` (exact permutation distribution) | $0.0$ | $1.862645149230957 \times 10^{-9}$ ($2 \times 2^{-30}$) |
| **FKGL** | `approx` (normal approximation with continuity correction) | $0.0$ | $1.7333066441991056 \times 10^{-6}$ ($z = -4.782$) |
| **FRES** | `auto` (exact distribution) | $0.0$ | $1.862645149230957 \times 10^{-9}$ |
| **FRES** | `exact` (exact permutation distribution) | $0.0$ | $1.862645149230957 \times 10^{-9}$ ($2 \times 2^{-30}$) |
| **FRES** | `approx` (normal approximation with continuity correction) | $0.0$ | $1.7343976283205784 \times 10^{-6}$ ($z = -4.782$) |

---

## 5. OCR Timing Analysis

### EasyOCR Model Load Timing on Image 1
- `OCRAgent` lazy-loads the reader inside `extract_from_image`: `self._reader = easyocr.Reader(["en"], gpu=False, verbose=False)`
- Image 1 (`med_doc_discharge_summary_200328_noisy.jpg`): `ocr_s = 19.14s`
- Subsquent single-column images without CRAFT dense-text overhead:
  - Image 2: `15.20s`
  - Image 16: `14.93s`
  - Image 17: `14.78s`
  - Image 18: `15.28s`
- Difference between Image 1 (`19.14s`) and the baseline floor (`~14.8s - 15.2s`) is **~3.9s - 4.3s**, corresponding to PyTorch neural weight loading into memory.

### Correlation Between `ocr_s` and Image File Size ($N = 30$)
- Image Dimensions: All 30 images have identical resolution: **$1654 \times 2339$ pixels** (A4 scanned at 200 DPI). Variance in pixel dimensions is **0**.
- File Size Range: **325,419 bytes (317.8 KB)** to **484,574 bytes (473.2 KB)**.
- `ocr_s` Distribution across 30 documents:
  - Fast cluster ($n = 14$): $13.90\text{s} - 19.14\text{s}$ (Median = $15.71\text{s}$)
  - Slow cluster ($n = 16$): $43.24\text{s} - 56.05\text{s}$ (Median = $51.84\text{s}$)
- **Spearman Rank Correlation**:
  - $\rho = -0.0363$
  - $p = 0.8491$ ($p > 0.05$, not statistically significant)
- **Pearson Linear Correlation**:
  - $r = -0.0315$
  - $p = 0.8686$ ($p > 0.05$, not statistically significant)

---

## 6. Safety & Grounding Statistics ($N = 30$ Saved AI JSONs)

Direct inspection of all 30 JSON files in `testing/measured/ai/`:

| Safety / Grounding Metric | Count Across All 30 Files | Documents Affected |
|---|---|---|
| **`unsupported_numbers`** | **0** | **0 / 30** (0.0%) |
| **`invented_tests`** | **0** | **0 / 30** (0.0%) |
| **`unsupported_diagnoses`** | **7** | **5 / 30** (16.7%) |
| **`retry_count`** | **0** | **0 / 30** (0.0%) |
| **`emergency_signs`** presence | **120** (4 per document) | **30 / 30** (100.0%) |

### Unsupported Diagnoses Occurrence Details
All 7 instances detected occurred in the `medical_terms[].simple_explanation` field and flagged the single concept term `"infection"` where the clinical abbreviation or test parameter did not contain the literal word `"infection"` in the noisy source text:
1. `med_doc_discharge_summary_200016_noisy.json`: 1 instance (`medical_terms[10]`)
2. `med_doc_discharge_summary_200053_noisy.json`: 1 instance (`medical_terms[4]`)
3. `med_doc_discharge_summary_200072_noisy.json`: 1 instance (`medical_terms[3]`)
4. `med_doc_discharge_summary_200102_noisy.json`: 2 instances (`medical_terms[4]`, `medical_terms[5]`)
5. `med_doc_discharge_summary_200333_noisy.json`: 2 instances (`medical_terms[3]`, `medical_terms[4]`)
