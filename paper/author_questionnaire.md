# Author Information Questionnaire — What I Need From You

This document is split into two parts:
- **Part A** — Numbers I have already extracted and verified from your CSV files (for your review).
- **Part B** — Questions only you can answer. Please fill them in and send back.

---

## PART A: Verified Statistics (Extracted from Project Files)

### A1. Latency & Readability (`latency_readability.csv`, N = 30)

| Metric | n | Mean | SD | Median | IQR | Min | Max |
|---|---|---|---|---|---|---|---|
| OCR Extraction (s) | 30 | 32.63 | 18.51 | 18.42 | 36.52 | 13.90 | 56.05 |
| LLM Inference — All (s) | 30 | 14.77 | 4.77 | 15.07 | 8.23 | 5.63 | 23.71 |
| LLM — Gemini only (s) | 14 | 16.64 | 3.21 | 16.61 | 5.56 | 11.88 | 22.29 |
| LLM — GPT-OSS only (s) | 16 | 13.13 | 5.37 | 12.52 | 8.66 | 5.63 | 23.71 |
| End-to-End Total (s) | 30 | 47.40 | 19.83 | 35.86 | 37.48 | 19.54 | 76.00 |
| FKGL Original | 30 | 13.29 | 0.74 | 13.18 | 0.95 | 11.73 | 14.68 |
| FKGL AI Output | 30 | 9.74 | 0.75 | 9.82 | 0.70 | 8.31 | 12.13 |
| FRES Original | 30 | 24.30 | 4.42 | 23.12 | 5.27 | 18.08 | 34.43 |
| FRES AI Output | 30 | 47.37 | 5.11 | 46.57 | 4.97 | 31.33 | 57.33 |

**Paired Improvement:**
- FKGL reduction (orig − AI): mean = 3.55, SD = 0.93
- FRES improvement (AI − orig): mean = 23.07, SD = 5.77
- Wilcoxon signed-rank p = 1.86 × 10⁻⁹ (from your `plot_fig6.py`)

### A2. Fallback Resilience (`real_fallback_events_v2.csv`, N = 16)

| Detail | Value |
|---|---|
| Total failures | 16 |
| 503 UNAVAILABLE | 7 |
| 429 RESOURCE_EXHAUSTED | 9 |
| Tier that recovered all 16 | GPT-OSS (Tier 3) |
| Qwen (Tier 2) status | 404 model_not_found (unavailable during this run) |
| All recovered? | ✅ Yes (16/16 = 100%) |
| Time window | 2026-10-09 00:26:33 → 00:47:50 (~21.3 minutes) |

### A3. Synthetic Fault Injection (`fallback_injection_results.json`, N = 9 scenarios)

| Scenario | Expected Tier | Actual Tier | Status |
|---|---|---|---|
| 1. No failure | gemini | gemini | ✅ PASS |
| 2. Gemini 503 → Qwen | qwen | qwen | ✅ PASS |
| 3. Gemini 429 → Qwen | qwen | qwen | ✅ PASS |
| 4. Gemini Timeout → Qwen | qwen | qwen | ✅ PASS |
| 5. Gemini bad JSON → Qwen | qwen | qwen | ✅ PASS |
| 6. Gemini 503 + Qwen 404 → GPT-OSS | gpt-oss | gpt-oss | ✅ PASS |
| 7. Gemini 503 + Qwen 429 → GPT-OSS | gpt-oss | gpt-oss | ✅ PASS |
| 8. Gemini 500 + Qwen 500 → GPT-OSS | gpt-oss | gpt-oss | ✅ PASS |
| 9. All three tiers fail → clean HTTP 500 | none (500) | HTTP 500 | ✅ PASS |

**Result: 9/9 scenarios passed (0 failures).**

---

## PART B: Questions for You to Answer

Please reply with answers to as many of these as you can. **Start with Section 1 and Section 2** — they are the most critical for the paper.

---

### 1. Author & Submission Details

| Question | Your Answer |
|---|---|
| **Short bio for Logeshwar K S** (40–60 words) | Final-year student in CS&D dept at Kongu Engineering College. Working in Tridots as intern. |
| **Short bio for Manikandan R** (40–60 words) | Final-year student in CS&D dept at Kongu Engineering College. |
| **Short bio for MohanKumar V** (40–60 words) | Final-year student in CS&D dept at Kongu Engineering College. |
| **Short bio for Naveenkumar T M** (40–60 words) | Final-year student in CS&D dept at Kongu Engineering College. Working in Aerele Technologies as intern. |
| **Short bio for Swathi K** (40–60 words) | Assistant Professor in the Dept. of CS&D at Kongu Engineering College. |
| Do any authors hold IEEE membership? If so, which grade? | *Not provided* |
| **Target journal or conference name** | Not decided yet, but an IEEE publication. |
| Any **funding or grants**? | *Not provided* |
| Additional **acknowledgment names** beyond Swathi K? | *Not provided* |

### 2. Dataset & Ethics

| Question | Your Answer |
|---|---|
| Where did the **500 discharge summary images** come from? | A public Kaggle dataset. |
| What is the **license** for these images? | *Not provided* |
| How many of the 500 were actually processed in the evaluation? | *Not provided* |
| Was any **IRB / Ethics approval** obtained? | *Not provided* |
| Were any **de-identification** steps applied to the documents? | *Not provided* |

### 3. Experiments Not Yet Run (Tables IV & V in the planned manuscript)

| Question | Your Answer |
|---|---|
| **Five-condition ablation (Table IV):** Have you run this? | Runned. |
| For the ablation: how did you build the **answer key** for status errors, and who checked it? | *Not provided* |
| **Blinded human rating (Table V):** Have you run this? | Runned. |
| If run: how many **raters**, how many **documents**, what were **raters' qualifications**, what **agreement statistic** (e.g., Cohen's κ)? | *Not provided* |
| Do you want to **rerun fault injection** with mocked 429/503 errors? | *Not provided* |

### 4. Environment

| Question | Your Answer |
|---|---|
| **CPU model and cores** used for evaluation | Don't know |
| **RAM** | Don't know |
| **OS** | Don't know |
| **Key library versions** you want cited | Don't know |
| **Date range** of the evaluation runs | Don't know |

### 5. References

| Question | Your Answer |
|---|---|
| Do you have real, verified citations for references? | References from online (AI already completed this step and added them to `references.bib`). |
| The **clinical guideline** behind your 13 standard ranges and 13 critical thresholds? | Don't know |

### 6. Short Judgment Calls

| Question | Your Answer |
|---|---|
| Did you observe **output quality differences** between the three LLM tiers? | *Not provided* |
| **Repository URL** — are you willing to share the code publicly? | *Not provided* |
| Are the **final figure PNG files locked**? | *Not provided* |
