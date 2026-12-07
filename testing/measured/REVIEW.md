# REVIEW.md: Verification, Diagnostics & Empirical Audit

Empirical analysis and verification answering all review questions using direct measurements and saved artifacts.

---

## 1. Scenario 1 Check (`testing/test_fallback_injection.py`)

- **Source Text Passed**: Extracted text from [`d:\edu\finalyr\naveen\test_report.pdf`](file:///d:/edu/finalyr/naveen/test_report.pdf) (a fictional report for patient "Rahul Sharma" presenting with Type 2 Diabetes Mellitus, elevated blood glucose, and Metformin).
- **Canned JSON Passed**: [`testing/measured/ai/med_doc_discharge_summary_200328_noisy.json`](file:///d:/edu/finalyr/naveen/testing/measured/ai/med_doc_discharge_summary_200328_noisy.json) (a discharge summary for patient "Pooja Joshi" with admission diagnosis and mentioned condition `"Hyperlipidemia"`).
- **Exact Grounding Flag Triggered**:
  - `type`: `unsupported_diagnosis`
  - `term`: `Hyperlipidemia`
  - `concept`: `Hyperlipidemia`
  - `field`: `mentioned_conditions`
  - `detail`: `"Condition 'Hyperlipidemia' in mentioned_conditions not found in report"`
- **Diagnosis**: The flag is an **artifact of the test setup**. The test injected a canned AI response from a hyperlipidemia patient document while providing the diabetic test PDF as the input document to `ResponseAgent`. `SafetyAgent` correctly flagged `"Hyperlipidemia"` as missing from Rahul Sharma's report and triggered attempt 1 retry.

---

## 2. Real Fallback Events CSV (v1 vs. v2 Comparison)

Re-extracted error messages verbatim from `run.log` into [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) without string substitution or truncation.

- **Total Rows**: 16
- **Rows Differing Between v1 and v2**: **16 / 16 (100%)**
- **Difference Cause**:
  - In `v1`: `gemini_error_message` was mapped to clean summarized message text (e.g. `"This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."` and `"Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash"`).
  - In `v2`: `gemini_error_message` captures the literal unparsed log payload including the status string and raw nested dictionary (e.g. `503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}`).
  - In `v2`: `qwen_error` preserves the prefix `Groq (qwen3.6-27b) API error:` in addition to the nested 404 payload.

---

## 3. Real Data Unsupported Diagnosis Breakdown ($N = 5$ Documents)

For the 5 documents from the 30-image measurement run whose saved JSON had an `unsupported_diagnosis` flag:

### Document 1: `med_doc_discharge_summary_200016_noisy`
- **Flagged Term**: `infection` (concept: `infection`, field: `medical_terms[10]`)
- **Exact AI Sentences**:
  - Item term: `fever`
  - Simple explanation: `"An abnormally high body temperature."`
  - Importance: `"This is a symptom that can indicate an infection or other health issue."`
- **OCR Text Lines with Related Words**:
  - Line 13 (*matches: `fever`*): `"DIET: Regular diet as tolerated. Maintain adequate oral hydration. ACTIVITY: Activity as tolerated; avoid strenuous exercise for week: FOLLOW-UP: Please follow up with your primary care physician (PCP) within 7-10 days. Return to the Emergency Room immediately if you experience severe chest pain, shortness of breath, uncontrolled bleeding; or fever greater than 101.5'F_"`

### Document 2: `med_doc_discharge_summary_200053_noisy`
- **Flagged Term**: `infection` (concept: `infection`, field: `medical_terms[4]`)
- **Exact AI Sentences**:
  - Item term: `Rapid Strep Test`
  - Simple explanation: `"A quick test used to check for a specific type of bacterial infection in the throat."`
  - Importance: `"This test helps identify a common bacterial infection."`
- **OCR Text Lines with Related Words**:
  - Line 6 (*matches: `pneumonia`*): `"1. CHIEF COMPLAINT & HISTORY OF PRESENT ILLNESS Patient presented to the emergency department with worsening symptoms consistent with Acute Bronchitis_ Upon admission, initial vitals were stabilized_ The patient reported that symptoms have been progressively worsening over the past 48 hours prior to admission: No history of recent trauma: 2. ADMISSION DIAGNOSIS Acute Bronchitis (ICD-1O: J20.9) IAL 3. HOSPITAL COURSE Patient presented with persistent cough and shortness of breath. Chest X-Ray confirmed no pneumonia: Treated with bronchodilators and a short course of oral steroids. Symptoms improved significantly."`
  - Line 11 (*matches: `fever`*): `"6. DISCHARGE INSTRUCTIONS & FOLLOW-UP DIET: Regular diet as tolerated: Maintain adequate oral hydration. ACTIVITY: Activity as tolerated; avoid strenuous exercise for 1 week: FOLLOW-UP: Please follow up with your primary care physician (PCP) within 7-10 days. Return to the Emergency Room immediately if you experience severe chest pain, shortness of breath, uncontrolled bleeding; or fever greater than 101.5'F_"`

### Document 3: `med_doc_discharge_summary_200072_noisy`
- **Flagged Term**: `infection` (concept: `infection`, field: `medical_terms[3]`)
- **Exact AI Sentences**:
  - Item term: `Chest X‑Ray`
  - Simple explanation: `"An imaging test that creates a picture of the lungs and chest structures."`
  - Importance: `"It is used to look for lung problems such as infection or fluid."`
- **OCR Text Lines with Related Words**:
  - Line 7 (*matches: `pneumonia`*): `"Patient presented to the emergency department with worsening symptoms consistent with Acute Bronchitis. Upon admission, initial vitals were stabilized: The patient reported that symptoms have been progressively worsening over the past 48 hours prior to admission. No history of recent trauma: 2. ADMISSION DIAGNOSIS Acute Bronchitis (ICD-10: J20.9) IAL 3. HOSPITAL COURSE Patient presented with persistent cough and shortness of breath: Chest X-Ray confirmed no pneumonia. Treated with bronchodilators and a short course of oral steroids. Symptoms improved significantly:"`
  - Line 13 (*matches: `fever`*): `"DIET: Regular diet as tolerated. Maintain adequate oral hydration. ACTIVITY: Activity as tolerated; avoid strenuous exercise for 1 week. FOLLOW-UP: Please follow up with your primary care physician (PCP) within 7-10 days. Return to the Emergency Room immediately if you experience severe chest pain, shortness of breath, uncontrolled bleeding; or fever greater than 101.5*F_"`

### Document 4: `med_doc_discharge_summary_200102_noisy`
- **Flagged Terms**:
  1. `infection` (concept: `infection`, field: `medical_terms[4]`)
     - Item term: `Rapid Strep Test`
     - Simple explanation: `"A quick test that checks for the presence of strep bacteria in the throat."`
     - Importance: `"This test is used to determine if a strep infection is present."`
  2. `infection` (concept: `infection`, field: `medical_terms[5]`)
     - Item term: `Chest X‑Ray`
     - Simple explanation: `"An imaging picture of the chest that shows the lungs, heart, and bones."`
     - Importance: `"This imaging study looks for problems such as infection or fluid in the lungs."`
- **OCR Text Lines with Related Words**:
  - Line 7 (*matches: `pneumonia`*): `"Patient presented to the emergency department with worsening symptoms consistent with Acute Bronchitis. Upon admission, initial vitals were stabilized. The patient reported that symptoms have been progressively worsening over the past 48 hours prior to admission. No history of recent trauma. 2. ADMISSION DIAGNOSIS Acute Bronchitis (ICD-10: J20.9) IAL 3. HOSPITAL COURSE Patient presented with persistent cough and shortness of breath: Chest X-Ray confirmed no pneumonia. Treated with bronchodilators and a short course of oral steroids. Symptoms improved significantly. 4.PERTINENT LABS & IMAGING During the course of the admission; the following diagnostic procedures were ordered and evaluated: Room and Board Semi-Private, Pharmacy Services, Spirometry, Rapid Strep Test, Medical/Surgical Supplies, Chest X-Ray, 1 View. Results were reviewed by the attending physician and incorporated into the care plan."`
  - Line 11 (*matches: `fever`*): `"DIET: Regular diet as tolerated: Maintain adequate oral hydration. ACTIVITY: Activity as tolerated; avoid strenuous exercise for 1 week: FOLLOW-UP: Please follow up with your primary care physician (PCP) within 7-10 days Return to the Emergency Room immediately if you experience severe chest pain, shortness of breath, uncontrolled bleeding; or fever greater than 101.5'F_"`

### Document 5: `med_doc_discharge_summary_200333_noisy`
- **Flagged Terms**:
  1. `infection` (concept: `infection`, field: `medical_terms[3]`)
     - Item term: `Chest X‑Ray`
     - Simple explanation: `"A radiographic image of the chest used to look at the lungs and heart."`
     - Importance: `"This imaging test checks for lung conditions such as infection."`
  2. `infection` (concept: `infection`, field: `medical_terms[4]`)
     - Item term: `Rapid Strep Test`
     - Simple explanation: `"A quick test that looks for streptococcal bacteria in the throat."`
     - Importance: `"This test screens for strep throat infection."`
- **OCR Text Lines with Related Words**:
  - Line 7 (*matches: `pneumonia`*): `"Patient presented to the emergency department with worsening symptoms consistent with Acute Bronchitis. Upon admission, initial vitals were stabilized The patient reported that symptoms have been progressively worsening over the past 48 hours prior to admission. No history of recent trauma: 2. ADMISSION DIAGNOSIS Acute Bronchitis (ICD-1O: J20.9) IAL 3. HOSPITAL COURSE Patient presented with persistent cough and shortness of breath: Chest X-Ray confirmed no pneumonia. Treated with bronchodilators and a short course of oral steroids. Symptoms improved significantly:"`
  - Line 12 (*matches: `fever`*): `"6. DISCHARGE INSTRUCTIONS & FOLLOW-UP DIET: Regular diet as tolerated. Maintain adequate oral hydration. ACTIVITY: Activity as tolerated; avoid strenuous exercise for week: FOLLOW-UP: Please follow up with your primary care physician (PCP) within 7-10 days. Return to the Emergency Room immediately if you experience severe chest pain, shortness of breath, uncontrolled bleeding; or fever greater than 101.59F"`

---

## 4. Live ResponseAgent Grounding Retry Execution

The 5 OCR texts were processed through the live `ResponseAgent` retry loop using live API inference without mocks (with 3-second sleep between requests).

- **Execution Script**: [`testing/test_retry_runner.py`](file:///d:/edu/finalyr/naveen/testing/test_retry_runner.py)
- **Results Output**: [`testing/measured/real_retry_results.json`](file:///d:/edu/finalyr/naveen/testing/measured/real_retry_results.json)

### Results Table

| Filename | Tier Used | Retry Count | Flags Before Retry (Attempt 0) | Flags After Retry (Attempt 1) | Flag Disappeared? |
|---|---|---|---|---|---|
| `med_doc_discharge_summary_200016_noisy` | `qwen` | 0 | None (clean generation) | None | **N/A (clean in attempt 0)** |
| `med_doc_discharge_summary_200053_noisy` | `qwen` | 1 | `infection` | `infection`, `infection` | **No** |
| `med_doc_discharge_summary_200072_noisy` | `gpt-oss` | 1 | `infection` | None | **Yes (100% eliminated)** |
| `med_doc_discharge_summary_200102_noisy` | `gpt-oss` | 1 | `infection`, `infection` | `infection` | **Partial (reduced 2 $\to$ 1)** |
| `med_doc_discharge_summary_200333_noisy` | `gpt-oss` | 1 | `infection`, `infection` | `infection` | **Partial (reduced 2 $\to$ 1)** |

- **Summary of Flags on Retry**:
  - 1 document generated clean in Attempt 0.
  - In 1 document (`med_doc_discharge_summary_200072_noisy`), retry with instruction completely cleared the flag.
  - In 2 documents (`med_doc_discharge_summary_200102_noisy`, `med_doc_discharge_summary_200333_noisy`), retry halved the flags from 2 to 1.
  - In 1 document (`med_doc_discharge_summary_200053_noisy`), the Qwen model repeated the term in a different field.

---

## 5. Emergency Signs Analysis ($N = 30$ Saved AI JSONs)

- **Total Emergency String Instances Across 30 Documents**: **120** (exactly 4 per document)
- **Distinct Emergency Strings**: **15**
- **Critical Alerts**: **0 / 120** are range_validator critical alerts.
- **Documents with any `test_results` Entry where `critical = true`**: **0 / 30 (0.0%)**.

All 15 distinct strings represent lexical, casing, or OCR digit variations of the 4 discharge warning signs printed in the hospital discharge instructions:

| Frequency | Emergency Sign String |
|---|---|
| 22 / 30 docs | `'Severe chest pain'` |
| 22 / 30 docs | `'Shortness of breath'` |
| 22 / 30 docs | `'Uncontrolled bleeding'` |
| 12 / 30 docs | `'Fever greater than 101.5°F'` |
| 7 / 30 docs | `'severe chest pain'` |
| 7 / 30 docs | `'shortness of breath'` |
| 7 / 30 docs | `'uncontrolled bleeding'` |
| 7 / 30 docs | `'fever greater than 101.5\'F'` |
| 5 / 30 docs | `'Fever greater than 101.5\'F'` |
| 3 / 30 docs | `'Fever greater than 101.59F'` |
| 2 / 30 docs | `'Fever greater than 101.58F'` |
| 1 / 30 docs | `'Return to the Emergency Room immediately if you experience severe chest pain.'` |
| 1 / 30 docs | `'Return to the Emergency Room immediately if you experience shortness of breath.'` |
| 1 / 30 docs | `'Return to the Emergency Room immediately if you experience uncontrolled bleeding.'` |
| 1 / 30 docs | `'Return to the Emergency Room immediately if you experience fever greater than 101.5\'F.'` |

---

## 6. OCR Timing Spearman Correlations ($N = 30$)

Computed between `ocr_s` and text/order metrics:

| Metric Pair | Spearman $\rho$ | $p$-value |
|---|---|---|
| **(a) `ocr_s` vs. OCR Word Count** | **$-0.2906$** | **$0.1193$** ($p > 0.05$) |
| **(b) `ocr_s` vs. OCR Character Count** | **$-0.2943$** | **$0.1144$** ($p > 0.05$) |
| **(c) `ocr_s` vs. Processing Order Index** | **$-0.5834$** | **$0.0007151$** ($p < 0.001$) |

---

## 7. Per-Tier N & Latency / Safety Summary

Aggregated from [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) and [`testing/measured/ai/*.json`](file:///d:/edu/finalyr/naveen/testing/measured/ai/):

| Tier | $n$ | Total Latency (`total_s` Mean $\pm$ SD) | Documents with $\ge 1$ Safety Flag of Any Type |
|---|---|---|---|
| **`gemini`** | 14 | $53.91 \pm 20.44\text{s}$ | **2 / 14 (14.3%)** |
| **`gpt-oss`** | 16 | $41.70 \pm 18.00\text{s}$ | **3 / 16 (18.8%)** |
| **All Tiers Combined** | 30 | $47.40 \pm 19.83\text{s}$ | **5 / 30 (16.7%)** |
