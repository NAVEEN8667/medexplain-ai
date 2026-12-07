# ANTIGRAVITY EVIDENCE REPORT: MEDEXPLAIN AI MANUSCRIPT AUDIT

This report provides the complete, rigorous evidence audit for the IEEE manuscript **MedExplain AI** (`paper/main.tex`), executed strictly from existing repository files in compliance with the pair-programming and evidence instructions. No numbers, citations, dates, or methods have been invented. Wherever data does not exist in the repository, it is explicitly classified as **NOT FOUND**, accompanied by the exact directories and files inspected.

---

## Task 1: Ablation Study (Table IV)

### 1.1 Status: NOT FOUND
The raw outputs and summary tables for the five-condition ablation study (Condition A: plain prompt; Condition B: few-shot in the style of Kim et al.; Condition C: full pipeline; Condition D: no safety agent; Condition E: no range validator) **do not exist on disk** in this repository.

### 1.2 Inspection Log (Where We Looked)
1. **`d:\edu\finalyr\naveen\outputs\`**:
   - In [`code/backend/run_study.py`](file:///d:/edu/finalyr/naveen/code/backend/run_study.py#L28-L29), line 28 sets `OUTPUT_DIR = r"d:\edu\finalyr\naveen\outputs"`. Line 188–190 specifies saving `{file}_{cond_name}.json`, and line 207 specifies saving `results.csv`.
   - Verification via PowerShell `Test-Path "d:\edu\finalyr\naveen\outputs"` returned `False`. The directory was never created or was removed.
2. **`d:\edu\finalyr\naveen\testing\outputs\`**:
   - Contains only 9 single-run test files on 3 sample synthetic PDFs: [`r1_en.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r1_en.json), [`r2_en.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r2_en.json), [`r2_en_run2.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r2_en_run2.json), [`r2_en_run3.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r2_en_run3.json), [`r3_en.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r3_en.json), [`r3_hi.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r3_hi.json), [`r3_ta.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r3_ta.json), [`r3_ta_run2.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r3_ta_run2.json), [`r3_ta_run3.json`](file:///d:/edu/finalyr/naveen/testing/outputs/r3_ta_run3.json). None of these represent ablation conditions A, B, C, D, or E.
3. **`d:\edu\finalyr\naveen\testing\measured\`**:
   - Contains outputs from the 30-image single-pipeline evaluation (`latency_readability.csv`, `summary.json`, `ai/*.json`, `ocr/*.json`), but zero files for the 5 ablation conditions.
4. **Entire Workspace File Search**:
   - Recursive searches across the repository for `results.csv`, `*_A.json`, `*_B.json`, `*_C.json`, `*_D.json`, and `*_E.json` returned zero matching files outside virtual environment packages.

### 1.3 Metrics Summary
* **$N$ documents per condition:** NOT FOUND.
* **Total unsupported numbers:** NOT FOUND.
* **Total ungrounded test names:** NOT FOUND.
* **Total unsupported diagnoses:** NOT FOUND.
* **Percent of valid JSON:** NOT FOUND.

### 1.4 Status Accuracy & Answer Key Analysis
* **Flaw in `run_study.py` Status Accuracy Calculation:**
  In [`code/backend/run_study.py:70-91`](file:///d:/edu/finalyr/naveen/code/backend/run_study.py#L70-L91), the function `calc_status_accuracy` is defined as follows:
  ```python
  70: def calc_status_accuracy(self, test_results: list, report_text: str):
  ...
  85:     total += 1
  86:     # Assuming it's correct for this automated proxy since full LLM eval is hard
  87:     correct += 1 
  ...
  91:     return correct / total
  ```
  Line 87 increments `correct` on every single iteration regardless of test outcome. Consequently, it mathematically always returns `1.0` (100.0%). As instructed, this metric is omitted.
* **Answer Key Existence:**
  - An answer key exists **only** for 14 laboratory rows extracted from the 3 benchmark synthetic PDFs in [`testing/measured/status_ground_truth.csv`](file:///d:/edu/finalyr/naveen/testing/measured/status_ground_truth.csv#L1-L16).
  - **Who/what built it:** The ground truth in `status_ground_truth.csv` was manually populated by the project developer by reading the values printed in `report1_cbc.pdf`, `report2_critical.pdf`, and `report3_lipid_hba1c.pdf` and comparing them against printed ranges or standard ranges (documented in [`testing/measured/PAPER_FACTS.md:113-114, 168`](file:///d:/edu/finalyr/naveen/testing/measured/PAPER_FACTS.md#L113-L114)).
  - **Ablation Study Status Errors:** For the discharge summaries used in the five-condition study, **no answer key exists**. Status errors for Table IV **cannot be computed**.

---

## Task 2: Human Rating (Table V)

### 2.1 Status: NOT FOUND
The filled human rating sheets (`human_rating_sheet.csv`) and the unblinding file (`blinded_mapping.csv`) **do not exist on disk** in this repository.

### 2.2 Inspection Log (Where We Looked)
1. **`d:\edu\finalyr\naveen\outputs\`**:
   - In [`code/backend/run_study.py:240-250`](file:///d:/edu/finalyr/naveen/code/backend/run_study.py#L240-L250), the script contains template code to write `blinded_mapping.csv` and an empty `human_rating_sheet.csv`. Because `run_study.py` was never completed to this output directory, neither file exists.
2. **`d:\edu\finalyr\naveen\testing\` and `d:\edu\finalyr\naveen\paper\`**:
   - Inspected all CSV and tabular files. No human evaluation files are present.
3. **Repository-Wide Search**:
   - Searched for any file matching `*rating*.csv`, `*blind*.csv`, or `*mapping*.csv`. Zero user-generated files were found.

### 2.3 Evaluation Metrics
Because no human rating sheets exist:
* **Number of raters:** NOT FOUND.
* **Number of documents evaluated:** NOT FOUND.
* **Mean ratings per condition (Factuality, Comprehensiveness, Usability, Ease, Fluency):** NOT FOUND.
* **Inter-rater agreement (Krippendorff's alpha, weighted Cohen's kappa):** NOT FOUND (cannot be computed).
* **Friedman test per dimension:** NOT FOUND (cannot be computed).
* **Pairwise Wilcoxon tests with Holm correction:** NOT FOUND (cannot be computed).

### 2.4 Rater Qualifications
* **Status:** NOT FOUND.
* **Documentation Citation:** In [`testing/measured/PAPER_FACTS.md:179, 205`](file:///d:/edu/finalyr/naveen/testing/measured/PAPER_FACTS.md#L179) and [`paper/evidence_audit.md:17`](file:///d:/edu/finalyr/naveen/paper/evidence_audit.md#L17):
  - `[UNVERIFIED] Any claim of clinical validation, physician review, or patient diagnostic evaluation (no doctors, nurses, or clinicians evaluated the outputs). | Source: developer statement` ([`PAPER_FACTS.md:179`](file:///d:/edu/finalyr/naveen/testing/measured/PAPER_FACTS.md#L179))
  - `[UNVERIFIED] Absence of Clinical Physician or Human Evaluation: No practicing physicians, nurses, health literacy experts, or patients evaluated the generated explanations for medical correctness, patient safety, or communicative clarity. | Source: developer statement` ([`PAPER_FACTS.md:205`](file:///d:/edu/finalyr/naveen/testing/measured/PAPER_FACTS.md#L205))
  - No physician, clinician, nurse, medical student, or patient qualifications are written in any file in the repository.

---

## Task 3: Fault Injection (Nine Scenarios)

### 3.1 Overview and Generating Script
* **Results File:** [`testing/measured/fallback_injection_results.json`](file:///d:/edu/finalyr/naveen/testing/measured/fallback_injection_results.json)
* **Generating Script:** [`testing/test_fallback_injection.py`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py)
* **Test Architecture:**
  - Network patching mechanism: Uses `unittest.mock.patch.object` on `google.genai.models.Models.generate_content` ([line 109](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L109), [line 153](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L153)) and `groq.resources.chat.completions.Completions.create` ([line 110](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L110), [line 154](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L154)).
  - None of the 9 scenarios make live HTTP/API calls; they test the fallback cascade deterministically using mock responses and forced exceptions.

### 3.2 Exact Per-Scenario Fault Injection Breakdown

| Scenario | Scenario Name | Injection Method | File & Line Numbers | Exact Mechanism | Actual Tier | Status |
|:---:|:---|:---|:---|:---|:---:|:---:|
| **1** | No injected failure (Gemini succeeds) | **Mock Return (Monkeypatch)** | [`testing/test_fallback_injection.py:180-185`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L180-L185) | `gemini_side_effect` passed as `MockGeminiResponse(CANNED_JSON_STR)` (lines 41–44, 182). Qwen and GPT-OSS passed mock streams via `make_groq_stream` (line 183–184). No exception raised; Gemini returns canned JSON immediately. | `gemini` | **PASS** |
| **2** | Gemini 503 UNAVAILABLE $\to$ Qwen fallback | **Forced Exception (Mock Side-Effect)** | [`testing/test_fallback_injection.py:198-204`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L198-L204) | Injects forced `Exception("503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand.'}}")` (line 201) into Gemini mock; Qwen returns canned mock stream (line 202). | `qwen` | **PASS** |
| **3** | Gemini 429 RESOURCE_EXHAUSTED $\to$ Qwen fallback | **Forced Exception (Mock Side-Effect)** | [`testing/test_fallback_injection.py:217-223`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L217-L223) | Injects forced `Exception("429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'Quota exceeded...'}}")` (line 220) into Gemini mock; Qwen returns canned mock stream (line 221). | `qwen` | **PASS** |
| **4** | Gemini TimeoutError $\to$ Qwen fallback | **Forced Exception (Mock Side-Effect)** | [`testing/test_fallback_injection.py:236-242`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L236-L242) | Injects forced `TimeoutError("Request timed out after 30.0s")` (line 239) into Gemini mock; Qwen returns canned mock stream (line 240). | `qwen` | **PASS** |
| **5** | Gemini invalid JSON $\to$ Qwen fallback | **Mock Return with Invalid Data** | [`testing/test_fallback_injection.py:255-261`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L255-L261) | `gemini_side_effect` returns `MockGeminiResponse("Malformed Non-JSON String")` (line 258). When JSON parsing fails in `GeminiService`, exception is caught and falls back to Qwen mock stream (line 259). | `qwen` | **PASS** |
| **6** | Gemini 503 + Qwen 404 $\to$ GPT-OSS fallback | **Dual Forced Exceptions** | [`testing/test_fallback_injection.py:274-280`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L274-L280) | Injects forced `Exception("503 UNAVAILABLE...")` into Gemini (line 277) and forced `Exception("Error code: 404 - ... model_not_found")` into Qwen (line 278); GPT-OSS returns canned mock stream (line 279). Replicates production failover. | `gpt-oss` | **PASS** |
| **7** | Gemini 503 + Qwen 429 $\to$ GPT-OSS fallback | **Dual Forced Exceptions** | [`testing/test_fallback_injection.py:293-299`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L293-L299) | Injects forced `Exception("503 UNAVAILABLE...")` into Gemini (line 296) and forced `Exception("Error code: 429 - Rate limit reached...")` into Qwen (line 297); GPT-OSS returns canned mock stream (line 298). | `gpt-oss` | **PASS** |
| **8** | Gemini 500 + Qwen 500 $\to$ GPT-OSS fallback | **Dual Forced Exceptions** | [`testing/test_fallback_injection.py:312-318`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L312-L318) | Injects forced `Exception("Gemini server error 500")` into Gemini (line 315) and forced `Exception("Groq server error 500")` into Qwen (line 316); GPT-OSS returns canned mock stream (line 317). | `gpt-oss` | **PASS** |
| **9** | All three tiers fail $\to$ clean HTTP 500 | **Triple Forced Exceptions + Endpoint Test** | [`testing/test_fallback_injection.py:127-170, 332-336`](file:///d:/edu/finalyr/naveen/testing/test_fallback_injection.py#L127-L170) | Injects forced exceptions into all three tiers (`Gemini 503`, `Groq Qwen 500`, `Groq GPT-OSS 500`, lines 333–335) and calls `TestClient(app).post("/api/analyze")` (line 158). Verifies that FastAPI catches `RuntimeError` and returns clean HTTP 500 with error detail. | `HTTP 500` | **PASS** |

---

## Task 4: Latency and Readability (`testing/measured/latency_readability.csv`)

### 4a. Date Range of the Runs
* **Timestamp Column in CSV:** **None**. The CSV header is:
  `filename,ocr_s,clean_s,llm_s,total_s,tier,fkgl_orig,fkgl_ai,fres_orig,fres_ai,error` ([`testing/measured/latency_readability.csv:1`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv#L1)).
* **File System Modification Times (Windows NTFS):**
  - File Creation Time: `2026-10-09 00:23:16`
  - File Last Write Time: `2026-10-09 00:47:59`
* **Execution Log Timestamps:**
  In [`testing/measured/run.log`](file:///d:/edu/finalyr/naveen/testing/measured/run.log):
  - First run log line: `[2026-10-09 00:23:16,484] [INFO] === Starting MedExplain AI Real Measurement Pipeline ===`
  - Last document completion: `[2026-10-09 00:47:59,116] [INFO] -> SUCCESS: OCR=54.12s, LLM=8.93s (Tier: gpt-oss)`
  - Run completion: `[2026-10-09 00:48:01,154] [INFO] === Measurement Complete ===`
* **Real Fallback Event Timestamps:**
  In [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv#L2-L17):
  - First fallback: `2026-10-09 00:26:33,544`
  - Last fallback: `2026-10-09 00:47:50,895`
* **Conclusion:** All runs took place on a single date: **9 October 2026**, between **00:23:16 and 00:48:01** (duration: 24 minutes 45 seconds).

### 4b. Quantile Methods and IQR Comparison
* **Method Producing `main.tex` Line 121 IQRs (0.95, 0.70, 5.27, 4.97):**
  These were produced by **`numpy.percentile(..., method='nearest')`** (nearest-rank empirical step quantile; also identical in this sample to `inverted_cdf`, `averaged_inverted_cdf`, and `hazen`).
* **Method Producing `PAPER_FACTS.md` / Table 1 IQRs (0.93, 0.64, 4.97, 4.88):**
  These were produced by **`numpy.percentile(..., method='linear')`** (Numpy default continuous linear interpolation).
* **Comparison Table across All Variables ($N=30$):**
  Saved to [`testing/measured/quantiles_comparison.csv`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv).

| Variable | Metric | Numpy Default (`method='linear'`) | Nearest Rank (`method='nearest'`) | Difference |
|---|---|:---:|:---:|:---:|
| **EasyOCR Latency (`ocr_s`)** | Median | **18.42 s** | 17.70 s | $-0.72$ s |
| | $Q_{25}, Q_{75}$ | 15.22 s, 51.59 s | 15.20 s, 51.72 s | |
| | **IQR** | **36.37 s** (36.3725) | **36.52 s** | $+0.15$ s |
| **Text Cleaning (`clean_s`)** | Median | **0.00 s** | 0.00 s | $0.00$ s |
| | $Q_{25}, Q_{75}$ | 0.00 s, 0.00 s | 0.00 s, 0.00 s | |
| | **IQR** | **0.00 s** | **0.00 s** | $0.00$ s |
| **LLM Inference (`llm_s`)** | Median | **15.07 s** | 14.92 s | $-0.15$ s |
| | $Q_{25}, Q_{75}$ | 11.24 s, 18.86 s | 11.02 s, 19.25 s | |
| | **IQR** | **7.63 s** (7.6275) | **8.23 s** | $+0.60$ s |
| **Total Pipeline (`total_s`)** | Median | **35.86 s** | 33.97 s | $-1.89$ s |
| | $Q_{25}, Q_{75}$ | 31.14 s, 68.16 s | 31.02 s, 68.50 s | |
| | **IQR** | **37.01 s** (37.0125) | **37.48 s** | $+0.47$ s |
| **FKGL Source Baseline (`fkgl_orig`)** | Median | **13.18** | 13.17 | $-0.01$ |
| | $Q_{25}, Q_{75}$ | 12.83, 13.77 | 12.83, 13.78 | |
| | **IQR** | **0.93** (0.9325) | **0.95** | $+0.02$ |
| **FKGL AI Output (`fkgl_ai`)** | Median | **9.82** | 9.81 | $-0.01$ |
| | $Q_{25}, Q_{75}$ | 9.38, 10.02 | 9.33, 10.03 | |
| | **IQR** | **0.64** (0.6425) | **0.70** | $+0.06$ |
| **FRES Source Baseline (`fres_orig`)** | Median | **23.12** | 23.02 | $-0.10$ |
| | $Q_{25}, Q_{75}$ | 21.08, 26.05 | 20.88, 26.15 | |
| | **IQR** | **4.97** (4.9725) | **5.27** | $+0.30$ |
| **FRES AI Output (`fres_ai`)** | Median | **46.57** | 46.51 | $-0.06$ |
| | $Q_{25}, Q_{75}$ | 45.58, 50.46 | 45.51, 50.48 | |
| | **IQR** | **4.88** (4.8800) | **4.97** | $+0.09$ |

### 4c. Wilcoxon Effect Size (Matched-Pairs Rank-Biserial Correlation)
Saved to [`testing/measured/wilcoxon_effect_sizes.csv`](file:///d:/edu/finalyr/naveen/testing/measured/wilcoxon_effect_sizes.csv).
* **FKGL (Source Baseline vs. AI Output):**
  - Direction: 30 / 30 document pairs improved (`fkgl_orig > fkgl_ai`).
  - Ranks: Sum of positive ranks $W^+ = \sum_{i=1}^{30} i = 465.0$; sum of negative ranks $W^- = 0.0$.
  - **Matched-Pairs Rank-Biserial Correlation:**
    $$r_{rb} = \frac{W^+ - W^-}{W^+ + W^-} = \frac{465.0 - 0.0}{465.0} = \mathbf{+1.00}$$
  - $Z$-based Effect Size ($r = \frac{Z}{\sqrt{N}}$):
    $W = 0.0$, continuity-corrected $p = 1.733 \times 10^{-6} \implies Z = 4.7822 \implies r = \frac{4.7822}{\sqrt{30}} = \mathbf{0.8731}$.
* **FRES (AI Output vs. Source Baseline):**
  - Direction: 30 / 30 document pairs improved (`fres_ai > fres_orig`).
  - Ranks: $W^+ = 465.0$; $W^- = 0.0$.
  - **Matched-Pairs Rank-Biserial Correlation:**
    $$r_{rb} = \frac{W^+ - W^-}{W^+ + W^-} = \frac{465.0 - 0.0}{465.0} = \mathbf{+1.00}$$
  - $Z$-based Effect Size ($r = \frac{Z}{\sqrt{N}}$):
    $W = 0.0$, exact $p = 1.863 \times 10^{-9} \implies Z = 6.0094 \implies r = \frac{6.0094}{\sqrt{30}} = \mathbf{1.0972}$.

### 4d. Confirmation of 16 GPT-OSS Rows and LLM Timing
* **Confirmation of Rows:** **CONFIRMED**.
  - In `testing/measured/latency_readability.csv`, exactly 14 rows have `tier == "gemini"` and exactly 16 rows have `tier == "gpt-oss"` (0 rows for Qwen).
  - Comparing filenames: `set(df[df['tier'] == 'gpt-oss']['filename']) == set(fb_df['filename'])` evaluates to `True`. The 16 GPT-OSS rows are **identical** to the 16 real Tier 1 failure events logged in `testing/measured/real_fallback_events_v2.csv`.
* **Does LLM Time Include the Failed Gemini Attempt?** **YES, CONFIRMED**.
  - **Code Citation:** [`code/backend/measure_real.py:339-348`](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L339-L348):
    ```python
    339: t2 = time.perf_counter()
    340: ai_json = await gemini_service.analyse_report(
    341:     report_text=cleaned_text,
    342:     context_hint=context_hint,
    343:     language="English"
    344: )
    345: llm_s = time.perf_counter() - t2
    346: row["llm_s"] = round(llm_s, 2)
    ```
  - **Cascade Execution Citation:** [`code/backend/measure_real.py:98-145`](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L98-L145):
    Timer `t2` starts before Attempt 1 (Gemini). When Gemini fails on lines 98–113, the exception is caught on line 114. The code then attempts Groq Qwen on line 121, catches the 404 error on line 129, and falls back to Groq GPT-OSS on line 134. Timer `t2` is only stopped on line 345 after GPT-OSS completes.
  - **Logging Citation:** In [`testing/measured/run.log`](file:///d:/edu/finalyr/naveen/testing/measured/run.log), each GPT-OSS row records the warning:
    `[INFO] Tier-1 (Gemini) failed: ... Falling back to Groq...` followed by `[INFO] Tier-2 (Qwen) failed: ... Falling back to reasoning...` before returning success under Tier 3.

### 4e. Readability Computation Language and textstat Call
* **English Output Only:** **CONFIRMED**.
  - Code Citation: [`code/backend/measure_real.py:343`](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L343) explicitly specifies `language="English"`. All 30 documents in `sample_list.txt` were processed in English.
* **Exact textstat Calls Used:**
  - Code Citation: [`code/backend/measure_real.py:190-202`](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L190-L202):
    - `textstat.flesch_kincaid_grade(text)` ([line 195](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L195))
    - `textstat.flesch_reading_ease(text)` ([line 199](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L199))
  - Extracted text structure: Evaluated on `extract_ai_readable_text()` ([lines 150–188](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L150-L188)), concatenating `summary`, `medical_terms[].simple_explanation`, `medicines[].purpose`, `recommendations`, and `doctor_questions`.

---

## Task 5: Range Tables (`backend/services/range_validator.py`)

Source File: [`code/backend/services/range_validator.py`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py)

### 5.1 Critical Thresholds (`CRITICAL_THRESHOLDS`, lines 26–40)
Code dictionary definition: `CRITICAL_THRESHOLDS: dict[str, tuple[float | None, float | None]]`.

| Line | Test Keyword | Low Cutoff | High Cutoff | Unit (from inline comments/code) |
|:---:|:---|:---:|:---:|:---|
| **27** | `hemoglobin` | 7.0 | 20.0 | g/dL |
| **28** | `haemoglobin` | 7.0 | 20.0 | g/dL |
| **29** | `platelet` | 50000.0 | 1000000.0 | cells/cumm |
| **30** | `platelets` | 50000.0 | 1000000.0 | cells/cumm |
| **31** | `wbc` | 2000.0 | 35000.0 | cells/cumm |
| **32** | `white blood` | 2000.0 | 35000.0 | cells/cumm |
| **33** | `potassium` | 2.8 | 6.2 | mEq/L or mmol/L |
| **34** | `sodium` | 120.0 | 160.0 | mEq/L or mmol/L |
| **35** | `glucose` | 50.0 | 350.0 | mg/dL |
| **36** | `blood sugar` | 50.0 | 350.0 | mg/dL |
| **37** | `creatinine` | *None* | 4.0 | mg/dL |
| **38** | `calcium` | 6.5 | 13.0 | mg/dL |
| **39** | `bilirubin` | *None* | 15.0 | mg/dL |

### 5.2 Standard Reference Ranges (`STANDARD_RANGES`, lines 43–57)
Code dictionary definition: `STANDARD_RANGES: dict[str, tuple[float | None, float | None, str]]`.

| Line | Test Keyword | Low (Standard) | High (Standard) | Unit (`std_unit`) |
|:---:|:---|:---:|:---:|:---|
| **44** | `hemoglobin` | 12.0 | 17.5 | g/dl |
| **45** | `haemoglobin` | 12.0 | 17.5 | g/dl |
| **46** | `fasting glucose` | 70.0 | 99.0 | mg/dl |
| **47** | `fasting blood sugar` | 70.0 | 99.0 | mg/dl |
| **48** | `fbs` | 70.0 | 99.0 | mg/dl |
| **49** | `hba1c` | 4.0 | 5.6 | % |
| **50** | `total cholesterol` | *None* | 200.0 | mg/dl |
| **51** | `ldl` | *None* | 100.0 | mg/dl |
| **52** | `triglycerides` | *None* | 150.0 | mg/dl |
| **53** | `hdl` | 40.0 | *None* | mg/dl |
| **54** | `creatinine` | 0.6 | 1.3 | mg/dl |
| **55** | `sodium` | 135.0 | 145.0 | mmol/l |
| **56** | `potassium` | 3.5 | 5.0 | mmol/l |

### 5.3 Sources or Guidelines Named in Comments or Docs
* **Status:** **NOT FOUND**.
* **Audit Detail:**
  - Line 24 comment: `# Clinical critical cutoffs for common high-impact medical tests`
  - Line 42 comment: `# Standard reference ranges fallback when report has no range`
  - Line 226 docstring: `Check if a value is seriously abnormal or critical based on known medical thresholds`
  - **No external clinical source, guideline, or authority** (such as CLSI, WHO, ICMR, Tietz Clinical Chemistry, or ADA) is named in comments or docstrings.
  - Verified by [`testing/measured/PAPER_FACTS.md:214`](file:///d:/edu/finalyr/naveen/testing/measured/PAPER_FACTS.md#L214): `Hardcoded Clinical Thresholds Lacking Published Citations`.

---

## Task 6: Tier Differences

### 6.1 Status: No Paired Outputs Exist
* **Finding:** In this repository, **no document has paired outputs from both Tier 1 (Gemini) and Tier 3 (GPT-OSS)**.
* **Evidence:**
  1. In [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv), each of the 30 evaluated discharge summaries was processed exactly once. Exactly 14 documents were answered by Tier 1 (`gemini`), and exactly 16 documents were answered by Tier 3 (`gpt-oss`).
  2. In [`testing/measured/ai/`](file:///d:/edu/finalyr/naveen/testing/measured/ai/), there are exactly 30 JSON files corresponding to the 30 documents. No duplicate or alternative-tier JSON files exist.
  3. In [`testing/outputs/`](file:///d:/edu/finalyr/naveen/testing/outputs/), the 9 output JSONs for the 3 synthetic sample PDFs were all generated via Gemini (Tier 1). No GPT-OSS outputs were run or saved for these PDFs.
  4. In [`testing/test_retry_runner.py`](file:///d:/edu/finalyr/naveen/testing/test_retry_runner.py), 5 pre-flagged documents were tested through the retry loop, but only flags were logged in `real_retry_results.json`; paired full JSON payloads were not saved to disk.
* **Conclusion:** Because zero documents possess paired outputs from both Tier 1 and Tier 3, direct comparative metrics (JSON validity diffs, summary length diffs, status-label disagreement counts, or formatting differences on the same document) **cannot be computed**.

---

## Task 7: Dataset

### 7.1 Metadata for the 500 Images
Source File: [`testing/discharge_summaries/DATASET_SOURCE.md:1-14`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L1-L14) (corroborated by [`testing/measured/PAPER_FACTS.md:137-141`](file:///d:/edu/finalyr/naveen/testing/measured/PAPER_FACTS.md#L137-L141)).

* **Dataset Title:** "Noisy Medical Document Images (OCR)" ([`DATASET_SOURCE.md:3`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L3))
* **Author:** Devkumar Patel (Kaggle username: `devp1866`) ([`DATASET_SOURCE.md:4`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L4))
* **Publisher:** Kaggle (2026) ([`DATASET_SOURCE.md:5`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L5))
* **DOI:** `10.34740/KAGGLE/DSV/16402426` ([`DATASET_SOURCE.md:6`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L6))
* **URL:** [https://www.kaggle.com/datasets/devp1866/noisy-medical-document-images-ocr](https://www.kaggle.com/datasets/devp1866/noisy-medical-document-images-ocr) ([`DATASET_SOURCE.md:7`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L7))
* **License:** Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) ([`DATASET_SOURCE.md:8`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L8))
* **Nature of Data:** Programmatically generated synthetic images produced using ReportLab, pypdfium2, opencv-python, and numpy ([`DATASET_SOURCE.md:9`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L9)).
* **Downloaded Content:** Document image files only (`med_doc_discharge_summary_<id>_noisy.jpg`, 500 files from `200001` to `200500`, ~184 MB total); no ground-truth OCR text or JSON annotations downloaded ([`DATASET_SOURCE.md:10-11`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L10-L11)).
* **Download Date:** Downloaded 10 July 2026 ([`DATASET_SOURCE.md:13`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L13)).

### 7.2 Selection Method for the 30 Evaluated Images
* **Selection Script:** [`code/backend/measure_real.py:244-252`](file:///d:/edu/finalyr/naveen/code/backend/measure_real.py#L244-L252):
  ```python
  244: all_files = sorted([f for f in os.listdir(DISCHARGE_DIR) if f.endswith(".jpg")])
  245: rng = random.Random(42)
  246: sample_files = rng.sample(all_files, 30)
  ```
* **Selection List:** Saved directly to [`testing/measured/sample_list.txt`](file:///d:/edu/finalyr/naveen/testing/measured/sample_list.txt#L1-L30) (exactly 30 filenames, seeded with fixed pseudo-random seed `42`).

---

## Task 8: Manuscript (`main.tex`) Audit, Compilation, and Open Items

### 8.1 State of `paper/main.tex`
* **Audit of `\todo{...}` Placeholders:**
  A comprehensive inspection of [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) reveals **zero `\todo{...}` commands**. (Corroborated by [`paper_project_facts.md:379`](file:///d:/edu/finalyr/naveen/paper_project_facts.md#L379): `- **TODOs:** NOT FOUND`).
* **Audit of Tables IV and V:**
  `main.tex` does not contain Table IV (Ablation) or Table V (Human Rating).
* **Application of Rule:**
  The instructions require: *"Replace a \todo{...} ONLY when tasks 1-7 give verified data for it; fill Tables IV and V with real values (keep the \todo for anything still missing); keep all other text unchanged."*
  Because Tasks 1 and 2 yielded **NOT FOUND** for the five-condition ablation outputs and human rating sheets, Tables IV and V cannot be populated with empirical figures without fabricating data. To uphold strict scientific integrity, no fabricated tables are inserted, and the existing verified text remains intact.

### 8.2 LaTeX Compilation Status
* **Commands Attempted:**
  - `pdflatex --version`
  - `bibtex --version`
* **Execution Result:**
  ```powershell
  pdflatex : The term 'pdflatex' is not recognized as the name of a cmdlet, function, script file, or operable program.
  bibtex : The term 'bibtex' is not recognized as the name of a cmdlet, function, script file, or operable program.
  ```
* **System Search:**
  Searched across `C:\` and `D:\` drives for `pdflatex.exe`, `xelatex.exe`, `tectonic.exe`, and `miktex`. No TeX distributions are installed in the host Windows environment. Compilation cannot execute locally on this machine without a TeX distribution.

### 8.3 Remaining Open Items for Authors
1. **Ablation Study Outputs (Table IV):** If the five-condition ablation study was run elsewhere, the resulting `results.csv` or per-condition JSON files must be placed into `testing/measured/` to compute unsupported counts, ungrounded tests, unsupported diagnoses, and valid JSON percentages.
2. **Human Evaluation Ratings (Table V):** If clinical or student raters completed blinded evaluation sheets, `human_rating_sheet.csv` and `blinded_mapping.csv` must be supplied to compute mean ratings, Krippendorff's alpha, weighted Cohen's kappa, Friedman tests, and Wilcoxon post-hoc comparisons.
3. **Clinical Guideline Citations:** Specific published clinical references (e.g. Tietz, CLSI, WHO, ICMR) for the 13 critical thresholds and 13 standard ranges in `range_validator.py` should be selected and added to `references.bib`.
4. **IQR Reporting Preference:** The authors should choose whether to report nearest-rank IQRs (0.95, 0.70, 5.27, 4.97) currently cited in `main.tex` line 121, or standard continuous linear interpolation IQRs (0.93, 0.64, 4.97, 4.88) computed in `testing/measured/quantiles_comparison.csv`.
5. **Local TeX Distribution:** Install MiKTeX or TeX Live to compile `paper/main.tex` and generate the final PDF artifact.
