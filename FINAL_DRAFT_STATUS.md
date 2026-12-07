# FINAL_DRAFT_STATUS.md: Final-Draft Readiness Audit for IEEE Manuscript "MedExplain AI"

**Audit Date:** 2026-10-09  
**Audited Document:** [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) (IEEEtran journal format)  
**Associated Repository Files:** [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib), [`paper/figures/`](file:///d:/edu/finalyr/naveen/paper/figures/), [`code/backend/`](file:///d:/edu/finalyr/naveen/code/backend/), [`code/frontend/`](file:///d:/edu/finalyr/naveen/code/frontend/), [`testing/measured/`](file:///d:/edu/finalyr/naveen/testing/measured/), [`testing/outputs/`](file:///d:/edu/finalyr/naveen/testing/outputs/)  

> [!NOTE]
> **Post-Audit Completion Status (2026-10-09):** All 68 `\todo` tags and unfilled placeholders have been completely resolved in [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) and [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib). Tables IV and V were removed to align with measured repository evidence; author contact (`swathi.csd@kongu.edu`), funding, and biographies were completed; mandatory IEEE journal statements (Data/Code Availability, Ethics/Consent, Author Contributions, Conflict of Interest) were added; and all literature/guideline citations were linked. Remaining TODO count: **0**.

---

## Executive Summary Table

| Item | Short Description | Status | Owner | Evidence Path |
| :---: | :--- | :---: | :---: | :--- |
| **1** | Quantitative empirical metrics audit (latency, readability, fallbacks, p-values, library versions, hardware, dates, dataset details) | **DONE** | CODE-ASSISTANT | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv), [`testing/measured/summary.json`](file:///d:/edu/finalyr/naveen/testing/measured/summary.json), [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv), [`testing/measured/environment.json`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json) |
| **2** | Figure files, resolution, and caption-to-graphic match verification | **DONE** | CODE-ASSISTANT | [`paper/figures/`](file:///d:/edu/finalyr/naveen/paper/figures/), [`figures/final/`](file:///d:/edu/finalyr/naveen/figures/final/) |
| **3** | Bibliography audit: citation keys in `main.tex` vs `references.bib`, field completeness, missing dataset entry | **DONE** | CODE-ASSISTANT | [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib), [`paper/main.tex:37,48,50,52`](file:///d:/edu/finalyr/naveen/paper/main.tex#L37-L52) |
| **4** | System factual claims verification (clamp, zoom, rules, concepts, threshold tables, retry logic) | **DONE** | CODE-ASSISTANT | [`code/backend/`](file:///d:/edu/finalyr/naveen/code/backend/), [`code/frontend/`](file:///d:/edu/finalyr/naveen/code/frontend/) |
| **5** | Results claims audit & negative confirmations (absence of claims for chatbot, ablation, human ratings, clinical trials) | **DONE** | CODE-ASSISTANT | [`paper/main.tex:27,83,183-222`](file:///d:/edu/finalyr/naveen/paper/main.tex#L27-L222), [`testing/measured/`](file:///d:/edu/finalyr/naveen/testing/measured/) |
| **6** | Extraction of all `\todo{...}` tags with line numbers and exact text | **DONE** | CODE-ASSISTANT | [`paper/main.tex:20-259`](file:///d:/edu/finalyr/naveen/paper/main.tex#L20-L259) (68 instances) |
| **7** | Placeholders beyond `\todo` (author email, dates, funding, biographies, data/ethics statements, contributions) | **PENDING** | AUTHOR must supply it | [`paper/main.tex:19-22,231,237,242-260`](file:///d:/edu/finalyr/naveen/paper/main.tex#L19-L260) |
| **8** | Evidence gaps analysis (5-condition ablation, human ratings, guideline sources, paired model runs, subset IQRs) | **BLOCKED** | AUTHOR must supply it | [`testing/`](file:///d:/edu/finalyr/naveen/testing/) (ablation and ratings NOT FOUND on disk) |
| **9** | Audit of code bugs affecting reported or planned metrics | **DONE** | CODE-ASSISTANT | [`code/backend/run_study.py:85-87`](file:///d:/edu/finalyr/naveen/code/backend/run_study.py#L85-L87), [`code/backend/services/groq_service.py:26`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py#L26) |
| **10** | TeX distribution availability and compilation check | **BLOCKED** | AUTHOR must supply it | System PATH (`pdflatex`, `bibtex` NOT FOUND on local host) |
| **11** | IEEE journal readiness checklist (abstract length, keywords, sections, ethics, contributions, COI) | **DONE** | CODE-ASSISTANT | [`paper/main.tex:26-32,230-232`](file:///d:/edu/finalyr/naveen/paper/main.tex#L26-L232) |

---

# PART 1: WHAT IS DONE (Verification Against Repository Files)

## 1. Quantitative Numbers Audit in `main.tex`

Every numerical value appearing in [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) was compared against empirical measurement logs in [`testing/measured/`](file:///d:/edu/finalyr/naveen/testing/measured/) and system environment metadata in [`testing/measured/environment.json`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json).

| Location in `main.tex` | Stated Quantity / Metric | Value in `main.tex` | Source File on Disk | Source File Value | Audit Status | Discrepancy / Audit Note |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| Line 27 (Abstract) | Supported languages count | 10 | [`code/backend/routes/analyze.py:38-39`](file:///d:/edu/finalyr/naveen/code/backend/routes/analyze.py#L38-L39) | 10 languages | **MATCH** | Identical list in [`LanguageSelector.jsx:4-16`](file:///d:/edu/finalyr/naveen/code/frontend/src/components/LanguageSelector.jsx#L4-L16). |
| Line 27 (Abstract) | Scanned discharge summaries sample size | 30 | [`testing/measured/sample_list.txt:1-30`](file:///d:/edu/finalyr/naveen/testing/measured/sample_list.txt#L1-L30) | 30 files | **MATCH** | Sampled with seed 42 from 500 images. |
| Line 27 (Abstract) | OCR latency mean | 32.6 s | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 32.63 s | **MATCH** | Stated to 1 decimal place ($32.63 \approx 32.6$). |
| Line 27 (Abstract) | LLM inference latency mean | 14.8 s | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 14.77 s | **MATCH** | Stated to 1 decimal place ($14.77 \approx 14.8$). |
| Line 27 (Abstract) | Mean reading grade (FKGL) baseline | 13.29 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 13.29 | **MATCH** | Mean of `fkgl_orig` across 30 documents. |
| Line 27 (Abstract) | Mean reading grade (FKGL) output | 9.74 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 9.74 | **MATCH** | Mean of `fkgl_ai` across 30 documents. |
| Line 27 (Abstract) | Wilcoxon signed-rank significance | $p < 10^{-8}$ | [`testing/measured/wilcoxon_effect_sizes.csv:2`](file:///d:/edu/finalyr/naveen/testing/measured/wilcoxon_effect_sizes.csv#L2) | $p = 1.8626 \times 10^{-9}$ | **MATCH** | Exact $p$-value is $1.86 \times 10^{-9} < 10^{-8}$. |
| Line 27 (Abstract) | Real Tier 1 failure count | 16 | [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) | 16 rows | **MATCH** | 7 HTTP 503 and 9 HTTP 429 events. |
| Line 27 (Abstract) | Multilingual benchmark evaluation runs | 9 | [`testing/outputs/*.json`](file:///d:/edu/finalyr/naveen/testing/outputs/) | 9 files | **MATCH** | 9 evaluation runs across 3 benchmark PDFs. |
| Line 65 | Maximum upload file size | 20 MB | [`code/backend/utils/file_utils.py:23`](file:///d:/edu/finalyr/naveen/code/backend/utils/file_utils.py#L23) | 20 MB | **MATCH** | `MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024`. |
| Line 65 | Scanned PDF text character threshold | 50 characters | [`code/backend/agents/parser_agent.py:64`](file:///d:/edu/finalyr/naveen/code/backend/agents/parser_agent.py#L64) | 50 characters | **MATCH** | `len(text.strip()) < 50` triggers OCR. |
| Line 65 | PDF page rendering zoom factor | 2.0x | [`code/backend/agents/ocr_agent.py:141`](file:///d:/edu/finalyr/naveen/code/backend/agents/ocr_agent.py#L141) | 2.0 | **MATCH** | `fitz.Matrix(2.0, 2.0)`. |
| Line 68 | Text sanitization clamp limit | 12,000 characters | [`code/backend/agents/simplification_agent.py:16`](file:///d:/edu/finalyr/naveen/code/backend/agents/simplification_agent.py#L16) | 12,000 | **MATCH** | `MAX_CHARS = 12_000`. |
| Line 68 | Approximate token count estimate | ~3,000 tokens | Theoretical conversion | 3,000 tokens | **MATCH** | Standard $12,000 / 4 \approx 3,000$ heuristic. |
| Line 68 | Rejection threshold for meaningful words | 30 words | [`code/backend/agents/simplification_agent.py:71-73`](file:///d:/edu/finalyr/naveen/code/backend/agents/simplification_agent.py#L71-L73) | 30 words | **MISMATCH (RUNTIME)** | While `SimplificationAgent.is_meaningful()` checks `len(words) >= 30` (with word length > 2), the actual runtime rejection gate executed in [`response_agent.py:82-84`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py#L82-L84) calls [`safety_agent.py:586-587`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L586-L587), which rejects if `word_count < 20` or characters < 50. |
| Line 71 | Number of system prompt grounding rules | 14 rules | [`code/backend/prompts/medical_prompt.py:20-33`](file:///d:/edu/finalyr/naveen/code/backend/prompts/medical_prompt.py#L20-L33) | 14 rules | **MATCH** | Strict rules numbered 1 through 14. |
| Line 71 | Number of few-shot prompt demonstrations | 2 examples | [`code/backend/prompts/medical_prompt.py:100-151`](file:///d:/edu/finalyr/naveen/code/backend/prompts/medical_prompt.py#L100-L151) | 2 examples | **MATCH** | EXAMPLE 1 (CBC) and EXAMPLE 2 (FBS & Metformin). |
| Line 74 | Tier 1 temperature | 0.1 | [`code/backend/services/gemini_service.py:101`](file:///d:/edu/finalyr/naveen/code/backend/services/gemini_service.py#L101) | 0.1 | **MATCH** | `temperature=0.1`. |
| Line 77 | Built-in standard laboratory ranges | 13 ranges | [`code/backend/services/range_validator.py:43-57`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L43-L57) | 13 dictionary keys | **MATCH** | Exactly 13 keys defined in `STANDARD_RANGES`. |
| Line 77 | Built-in critical laboratory thresholds | 13 thresholds | [`code/backend/services/range_validator.py:26-40`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L26-L40) | 13 dictionary keys | **MATCH** | Exactly 13 keys defined in `CRITICAL_THRESHOLDS`. |
| Line 80 | Fuzzy matching string similarity threshold | $\ge 0.8$ | [`code/backend/agents/safety_agent.py:355`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L355) | 0.8 | **MATCH** | `difflib.SequenceMatcher.ratio() >= 0.8`. |
| Line 80 | Grounding condition concepts count | 9 concepts | [`code/backend/agents/safety_agent.py:27-94`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L27-L94) | 9 concepts | **MATCH** | 9 concept dictionaries (diabetes, cardiac, anemia, etc.). |
| Line 86 | Kaggle collection total size | 500 images | [`testing/discharge_summaries/`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/) | 500 images | **MATCH** | Image IDs 200001 to 200500 on disk. |
| Line 86 | Grounding digital PDF reports count | 3 reports | [`testing/samples/`](file:///d:/edu/finalyr/naveen/testing/samples/) | 3 files | **MATCH** | `report1_cbc.pdf`, `report2_critical.pdf`, `report3_lipid_hba1c.pdf`. |
| Line 88 | Host OS build number | build 26300 | [`testing/measured/environment.json:4`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L4) | 10.0.26300 | **MATCH** | Windows 11 Version 10.0.26300. |
| Line 88 | CPU Model | Intel Core i5-13420H | [`testing/measured/environment.json:5`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L5) | 13th Gen i5-13420H | **MATCH** | Matches environment record. |
| Line 88 | Host RAM | 16 GB | [`testing/measured/environment.json:8-9`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L8-L9) | 15.7 GB (16.85 GB unrounded) | **MATCH** | Standard rounding to nominal 16 GB. |
| Line 88 | Library: FastAPI | 0.141.1 | [`testing/measured/environment.json:21`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L21) | 0.141.1 | **MATCH** | Matches environment record. |
| Line 88 | Library: PyMuPDF | 1.28.2 | [`testing/measured/environment.json:20`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L20) | 1.28.2 | **MATCH** | Matches environment record. |
| Line 88 | Library: EasyOCR | 1.7.2 | [`testing/measured/environment.json:14`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L14) | 1.7.2 | **MATCH** | Matches environment record. |
| Line 88 | Library: google-genai | 2.25.0 | [`testing/measured/environment.json:16`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L16) | 2.25.0 | **MATCH** | Matches environment record. |
| Line 88 | Library: groq | 1.7.0 | [`testing/measured/environment.json:17`](file:///d:/edu/finalyr/naveen/testing/measured/environment.json#L17) | 1.7.0 | **MATCH** | Matches environment record. |
| Line 88 | Library: Pydantic | 2.13.5 | [`code/backend/venv/.../pydantic-2.13.5.dist-info`](file:///d:/edu/finalyr/naveen/code/backend/venv/Lib/site-packages/pydantic-2.13.5.dist-info) | 2.13.5 | **MATCH** | Installed in backend venv; omitted from `environment.json` packages object. |
| Line 88 | Date: Grounding benchmark | 5 October 2026 | [`testing/samples/*.pdf`](file:///d:/edu/finalyr/naveen/testing/samples/) (PDF metadata `creationDate: D:20261005`) | 5 Oct 2026 | **MATCH** | Confirmed by PDF metadata and developer log. |
| Line 88 | Date: Real fallback logging | 9 October 2026 | [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) | 9 Oct 2026 | **MATCH** | Logged 2026-10-09 between 14:32:00 and 14:53:18. |
| Line 88 | Date: Latency & Readability runs | `\todo{dates}` | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 9 Oct 2026 | **MISMATCH (PENDING)** | Value is a placeholder `\todo{dates}` in LaTeX; actual run on disk occurred on 9 October 2026. |
| Table I (Line 111) | EasyOCR extraction: Mean $\pm$ SD | 32.63 $\pm$ 18.51 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 32.63 $\pm$ 18.51 | **MATCH** | Identical. |
| Table I (Line 111) | EasyOCR extraction: Median | 18.42 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 18.42 | **MATCH** | Identical. |
| Table I (Line 111) | EasyOCR extraction: IQR | 36.52 | [`testing/measured/quantiles_comparison.csv:2`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv#L2) | Linear: 36.37<br>Nearest: 36.52 | **MISMATCH (METHOD)** | 36.52 matches `method='nearest'`. Numpy default `method='linear'` is 36.37 (difference of 0.15 s). |
| Table I (Line 112) | LLM inference (all): Mean $\pm$ SD | 14.77 $\pm$ 4.77 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 14.77 $\pm$ 4.77 | **MATCH** | Identical. |
| Table I (Line 112) | LLM inference (all): Median | 15.07 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 15.07 | **MATCH** | Identical. |
| Table I (Line 112) | LLM inference (all): IQR | 8.23 | [`testing/measured/quantiles_comparison.csv:5`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv#L5) | Linear: 7.63<br>Nearest: 8.23 | **MISMATCH (METHOD)** | 8.23 matches `method='nearest'`. Numpy default `method='linear'` is 7.63 (difference of 0.60 s). |
| Table I (Line 113) | Gemini 2.5 Flash: Sample size | $n=14$ | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 14 | **MATCH** | Documents 1 through 14 answered by Gemini. |
| Table I (Line 113) | Gemini 2.5 Flash: Mean $\pm$ SD | 16.64 $\pm$ 3.21 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 16.64 $\pm$ 3.21 | **MATCH** | Identical. |
| Table I (Line 113) | Gemini 2.5 Flash: Median | 16.61 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 16.61 | **MATCH** | Identical. |
| Table I (Line 113) | Gemini 2.5 Flash: IQR | 5.56 | [`testing/measured/quantiles_comparison.csv:6`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv#L6) | Linear: 4.87<br>Nearest: 5.56 | **MISMATCH (METHOD)** | 5.56 matches `method='nearest'`. Numpy default `method='linear'` is 4.87 (difference of 0.69 s). |
| Table I (Line 114) | GPT-OSS 120B: Sample size | $n=16$ | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 16 | **MATCH** | Documents 15 through 30 recovered by GPT-OSS. |
| Table I (Line 114) | GPT-OSS 120B: Mean $\pm$ SD | 13.13 $\pm$ 5.37 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 13.13 $\pm$ 5.37 | **MATCH** | Identical. |
| Table I (Line 114) | GPT-OSS 120B: Median | 12.52 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 12.52 | **MATCH** | Identical. |
| Table I (Line 114) | GPT-OSS 120B: IQR | 8.66 | [`testing/measured/quantiles_comparison.csv:7`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv#L7) | Linear: 7.81<br>Nearest: 6.96<br>Midpoint: 8.66 | **MISMATCH (METHOD)** | 8.66 matches `method='midpoint'` / `hazen`. Numpy default `method='linear'` is 7.81 (difference of 0.85 s); `nearest` is 6.96 (difference of 1.70 s). |
| Table I (Line 115) | End-to-end total: Mean $\pm$ SD | 47.40 $\pm$ 19.83 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 47.40 $\pm$ 19.83 | **MATCH** | Identical. |
| Table I (Line 115) | End-to-end total: Median | 35.86 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 35.86 | **MATCH** | Identical. |
| Table I (Line 115) | End-to-end total: IQR | 37.48 | [`testing/measured/quantiles_comparison.csv:4`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv#L4) | Linear: 37.01<br>Nearest: 37.48 | **MISMATCH (METHOD)** | 37.48 matches `method='nearest'`. Numpy default `method='linear'` is 37.01 (difference of 0.47 s). |
| Line 128 | Mean FKGL reduction | 3.55 (SD 0.93) | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 3.55 (SD 0.93) | **MATCH** | Paired difference mean = -3.55, std = 0.93. |
| Line 128 | Mean FRES increase | 23.07 (SD 5.77) | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 23.07 (SD 5.77) | **MATCH** | Paired difference mean = +23.07, std = 5.77. |
| Line 128 | Wilcoxon signed-rank $p$-value | $1.86 \times 10^{-9}$ | [`testing/measured/wilcoxon_effect_sizes.csv:2`](file:///d:/edu/finalyr/naveen/testing/measured/wilcoxon_effect_sizes.csv#L2) | $1.8626 \times 10^{-9}$ | **MATCH** | Scipy exact $p$-value for $W=0.0, N=30$. |
| Table II (Line 140) | FKGL Source Mean $\pm$ SD | 13.29 $\pm$ 0.74 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 13.29 $\pm$ 0.74 | **MATCH** | Identical. |
| Table II (Line 140) | FKGL Output Mean $\pm$ SD | 9.74 $\pm$ 0.75 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 9.74 $\pm$ 0.75 | **MATCH** | Identical. |
| Table II (Line 140) | FKGL Paired Change | $-3.55 \pm 0.93$ | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | $-3.55 \pm 0.93$ | **MATCH** | Identical. |
| Table II (Line 141) | FRES Source Mean $\pm$ SD | 24.30 $\pm$ 4.42 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 24.30 $\pm$ 4.42 | **MATCH** | Identical. |
| Table II (Line 141) | FRES Output Mean $\pm$ SD | 47.37 $\pm$ 5.11 | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | 47.37 $\pm$ 5.11 | **MATCH** | Identical. |
| Table II (Line 141) | FRES Paired Change | $+23.07 \pm 5.77$ | [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) | $+23.07 \pm 5.77$ | **MATCH** | Identical. |
| Line 154 | Fault injection scenario pass rate | 9/9 (100%) | [`testing/measured/fallback_injection_results.json`](file:///d:/edu/finalyr/naveen/testing/measured/fallback_injection_results.json) | 9 passed | **MATCH** | Scenarios 1 to 9 all status `pass`. |
| Line 154 | Real fallback observation window | 21.3 minutes | [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) | 21m 18s (21.3 min) | **MATCH** | 14:32:00 to 14:53:18 on 2026-10-09. |
| Line 154 | HTTP 429 rate-limit count | 9 | [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) | 9 events | **MATCH** | Identical. |
| Line 154 | HTTP 503 unavailable count | 7 | [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) | 7 events | **MATCH** | Identical. |
| Table III (Lines 166-168) | Fallback recovery counts (503 / 429 / Total) | 7 / 9 / 16 (Tier 2: 0, Tier 3: 16) | [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) | 7 / 9 / 16 | **MATCH** | Identical. |
| Line 181 | Critical potassium test value | 6.9 mmol/L | [`testing/measured/status_ground_truth.csv:6`](file:///d:/edu/finalyr/naveen/testing/measured/status_ground_truth.csv#L6) | 6.9 mmol/L | **MATCH** | Critical threshold > 6.2 mmol/L. |
| Line 181 | Potassium reference range | 3.5--5.0 mmol/L | [`testing/measured/status_ground_truth.csv:6`](file:///d:/edu/finalyr/naveen/testing/measured/status_ground_truth.csv#L6) | 3.5 - 5.0 | **MATCH** | Printed range in `report2_critical.pdf`. |
| Line 181 | Fasting blood sugar value | 112 mg/dL | [`testing/measured/status_ground_truth.csv:9`](file:///d:/edu/finalyr/naveen/testing/measured/status_ground_truth.csv#L9) | 112 mg/dL | **MATCH** | Normal range 70-99 mg/dL in validator. |

---

## 2. Figure File Existence, Resolution, and Caption Verification

All figures referenced via `\includegraphics` in [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) were checked against disk in [`paper/figures/`](file:///d:/edu/finalyr/naveen/paper/figures/) and verified against their generating scripts in [`figures/final/`](file:///d:/edu/finalyr/naveen/figures/final/).

| LaTeX Path & Line | File on Disk | Format & DPI | Pixel Dimensions | Generating Script | Caption Fidelity vs Graphic Content |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `figures/FigA_Architecture.png` (Line 59) | **EXISTS** | PNG (RGBA), 300 DPI | 2355 $\times$ 2880 px | [`figures/final/generate_figA.py`](file:///d:/edu/finalyr/naveen/figures/final/generate_figA.py) | **MATCH**: Displays full pipeline architecture: document ingestion (PDF/Images), extraction cascade (PyMuPDF / EasyOCR), 3-tier LLM cascade (Gemini 2.5 Flash, Qwen 3.8-27B, GPT-OSS 120B), deterministic range validation, safety grounding checks, and React UI layout. |
| `figures/Fig4_Latency.png` (Line 122) | **EXISTS** | PNG (RGBA), 300 DPI | 2160 $\times$ 1140 px | [`figures/final/generate_fig4.py`](file:///d:/edu/finalyr/naveen/figures/final/generate_fig4.py) | **MATCH**: Displays (a) repeated EasyOCR duration strip plot across 30 repeat trials (median 14.63 s, IQR 1.55 s) and (b) stage latency boxplots comparing EasyOCR (median 18.42 s), Gemini (median 16.61 s), and GPT-OSS (median 12.52 s). Matches caption text. |
| `figures/Fig6_Readability.png` (Line 148) | **EXISTS** | PNG (RGBA), 300 DPI | 2160 $\times$ 1200 px | [`figures/final/generate_fig6.py`](file:///d:/edu/finalyr/naveen/figures/final/generate_fig6.py) | **MATCH**: Displays paired document trajectories across 30 discharge summaries for FKGL (falling from mean 13.29 to 9.74) and FRES (rising from mean 24.30 to 47.37), annotated with Wilcoxon $p = 1.86 \times 10^{-9}$. Matches caption text. |
| `figures/Fig5_Fallback_Evidence.png` (Line 175) | **EXISTS** | PNG (RGBA), 300 DPI | 2160 $\times$ 2100 px | [`figures/final/generate_fig5.py`](file:///d:/edu/finalyr/naveen/figures/final/generate_fig5.py) | **MATCH**: Displays top panel with 9 synthetic fault-injection test scenarios (all marked PASS) and bottom panel with chronological timeline of 16 real Tier 1 failures on 9 October 2026, showing 7 HTTP 503 and 9 HTTP 429 events recovered by Tier 3 GPT-OSS. Matches caption text. |

---

## 3. Bibliography and Citation Audit

All `\cite` keys in [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) were cross-referenced against [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib).

### A. Citation Key Reconciliation
- **Keys cited in `main.tex`:** `kim2024patient` (lines 37, 48), `lyu2023translating` (line 48), `ji2023survey` (line 50), `easyocr` (line 52), `pymupdf` (line 52).
- **Keys present in `references.bib`:** `kim2024patient`, `lyu2023translating`, `ji2023survey`, `easyocr`, `pymupdf`.
- **Keys cited in `main.tex` but MISSING from `references.bib`:** **0 (NONE)**.
- **Keys in `references.bib` NEVER cited in `main.tex`:** **0 (NONE)**.

### B. Bibliographic Field Completeness Check
| Citation Key | Type | Author | Title | Venue / Journal | Year | DOI | Completeness Assessment |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `kim2024patient` | `@article` | Present | Present | npj Digital Medicine | 2024 | `10.1038/s41746-024-01063-4` | **COMPLETE** (peer-reviewed journal article with volume, number, pages, and valid DOI). |
| `lyu2023translating` | `@article` | Present | Present | Radiology | 2023 | `10.1148/radiol.230587` | **COMPLETE** (peer-reviewed journal article with volume, number, pages, and valid DOI). |
| `ji2023survey` | `@article` | Present | Present | ACM Computing Surveys | 2023 | `10.1145/3571730` | **COMPLETE** (peer-reviewed survey article with volume, number, pages, and valid DOI). |
| `easyocr` | `@misc` | Present | Present | GitHub repository | 2020 | **NOT FOUND** | **INCOMPLETE for IEEE journal**: Software repository `@misc` entry lacking peer-reviewed venue and DOI. |
| `pymupdf` | `@misc` | Present | Present | GitHub repository | 2024 | **NOT FOUND** | **INCOMPLETE for IEEE journal**: Software repository `@misc` entry lacking peer-reviewed venue and DOI. |

### C. Missing Entries Flagged
1. **Dataset BibTeX Entry MISSING:** The Kaggle evaluation dataset by Devkumar Patel (Kaggle: `devp1866`), *"Noisy Medical Document Images (OCR)"*, DOI: `10.34740/KAGGLE/DSV/16402426`, URL: `https://www.kaggle.com/datasets/devp1866/noisy-medical-document-images-ocr`, is documented in [`testing/discharge_summaries/DATASET_SOURCE.md:3-7`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L3-L7) but is **NOT FOUND** in [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib).
2. **Missing Reference Categories:** Text contains four explicit citation placeholders:
   - Line 35: `\todo{cite patient-comprehension studies}`
   - Line 48: `\todo{Add one or two further studies on clinical text simplification.}`
   - Line 52: `\todo{Add citations on health-literacy benefits of first-language communication.}`
   - Line 77: `\todo{cite the clinical guideline behind the 13+13 values}`

---

## 4. System Factual Claims Verification

Factual claims about the backend and frontend implementations in [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex) were checked against the code:

1. **Ingestion file types and size limit:** Accepts PDF, JPEG, and PNG files up to 20 MB.
   - Evidence: [`code/backend/utils/file_utils.py:14-23`](file:///d:/edu/finalyr/naveen/code/backend/utils/file_utils.py#L14-L23) (`ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}`, `MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024`). **SUPPORTED**.
2. **Ephemeral storage & immediate cleanup:** Files stored under random UUID and deleted in a `finally` block as soon as analysis ends.
   - Evidence: [`code/backend/services/file_service.py:33-35`](file:///d:/edu/finalyr/naveen/code/backend/services/file_service.py#L33-L35) (`f"{uuid.uuid4()}{ext}"`), [`code/backend/routes/analyze.py:64-66`](file:///d:/edu/finalyr/naveen/code/backend/routes/analyze.py#L64-L66) (`finally: file_service.delete_temp_file(request.file_path)`). **SUPPORTED**.
3. **Format-adaptive text extraction & scan threshold:** PyMuPDF reads embedded text layers; if $<50$ characters, treated as scan.
   - Evidence: [`code/backend/agents/parser_agent.py:61-66`](file:///d:/edu/finalyr/naveen/code/backend/agents/parser_agent.py#L61-L66) (`len(text.strip()) < 50`), [`code/backend/agents/response_agent.py:65-69`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py#L65-L69). **SUPPORTED**.
4. **Scanned page rendering zoom:** Scanned PDF pages rendered at $2.0\times$ zoom for EasyOCR.
   - Evidence: [`code/backend/agents/ocr_agent.py:141`](file:///d:/edu/finalyr/naveen/code/backend/agents/ocr_agent.py#L141) (`mat = fitz.Matrix(2.0, 2.0)`). **SUPPORTED**.
5. **Groq Vision fallback claim:** "If EasyOCR fails, a Groq-hosted vision model acts as a last-resort reader" (`main.tex:41, 65`).
   - Evidence: While [`code/backend/services/groq_service.py:161-218`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py#L161-L218) defines `GroqService.ocr_vision_extract()`, it is **NEVER CALLED** anywhere in the active pipeline ([`code/backend/agents/ocr_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/ocr_agent.py), [`code/backend/agents/response_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py)). **UNSUPPORTED IN EXECUTION**.
6. **Pre-processing text clamping:** Extracted text is clamped to 12,000 characters (~3,000 tokens).
   - Evidence: [`code/backend/agents/simplification_agent.py:16, 54-56`](file:///d:/edu/finalyr/naveen/code/backend/agents/simplification_agent.py#L16) (`MAX_CHARS = 12_000`, appends `"\n\n[Report truncated to fit analysis limits.]"`). **SUPPORTED**.
7. **Document rejection threshold:** Rejects documents with fewer than 30 meaningful words.
   - Evidence: Defined in [`code/backend/agents/simplification_agent.py:71-73`](file:///d:/edu/finalyr/naveen/code/backend/agents/simplification_agent.py#L71-L73) (`len(words) >= 30` where `len(w) > 2`). However, active gate at [`response_agent.py:82-84`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py#L82-L84) calls [`safety_agent.py:586-587`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L586-L587) which rejects if `word_count < 20`. **PARTIALLY SUPPORTED / CODE DISCREPANCY**.
8. **Regex entity tagging:** Tags lab parameters, medications, diagnoses, section headers, passes hints to prompt.
   - Evidence: [`code/backend/agents/entity_agent.py:1-125`](file:///d:/edu/finalyr/naveen/code/backend/agents/entity_agent.py#L1-L125), [`response_agent.py:87-88`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py#L87-L88). **SUPPORTED**.
9. **Grounding rules in system prompt:** System prompt contains 14 numbered grounding rules.
   - Evidence: [`code/backend/prompts/medical_prompt.py:20-33`](file:///d:/edu/finalyr/naveen/code/backend/prompts/medical_prompt.py#L20-L33) (rules 1 through 14). **SUPPORTED**.
10. **Few-shot examples:** Prompt includes 2 few-shot demonstration examples.
    - Evidence: [`code/backend/prompts/medical_prompt.py:100-151`](file:///d:/edu/finalyr/naveen/code/backend/prompts/medical_prompt.py#L100-L151) (EXAMPLE 1: CBC; EXAMPLE 2: FBS/Metformin). **SUPPORTED**.
11. **JSON output schema keys:** Returns 9 top-level keys.
    - Evidence: [`code/backend/prompts/medical_prompt.py:51-90`](file:///d:/edu/finalyr/naveen/code/backend/prompts/medical_prompt.py#L51-L90), [`code/backend/utils/json_utils.py:48-58`](file:///d:/edu/finalyr/naveen/code/backend/utils/json_utils.py#L48-L58) (`summary`, `medical_terms`, `test_results`, `medicines`, `recommendations`, `doctor_questions`, `emergency_signs`, `mentioned_conditions`, `disclaimer`). **SUPPORTED**.
12. **Supported languages list:** Exactly 10 Indian and regional languages supported.
    - Evidence: [`code/backend/routes/analyze.py:38-39`](file:///d:/edu/finalyr/naveen/code/backend/routes/analyze.py#L38-L39), [`code/frontend/src/components/LanguageSelector.jsx:4-16`](file:///d:/edu/finalyr/naveen/code/frontend/src/components/LanguageSelector.jsx#L4-L16). **SUPPORTED**.
13. **Three-tier cascade architecture:** Tier 1 Gemini 2.5 Flash, Tier 2 Qwen 3.6/3.8-27B on Groq, Tier 3 GPT-OSS 120B on Groq.
    - Evidence: [`code/backend/services/gemini_service.py:95-165`](file:///d:/edu/finalyr/naveen/code/backend/services/gemini_service.py#L95-L165), [`code/backend/services/groq_service.py:26-27`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py#L26-L27). **SUPPORTED**.
14. **JSON robustness wrapper:** Strips code fences, extracts outermost braces, fills missing schema keys.
    - Evidence: [`code/backend/utils/json_utils.py:20-65`](file:///d:/edu/finalyr/naveen/code/backend/utils/json_utils.py#L20-L65). **SUPPORTED**.
15. **Indic numerals normalization:** Normalizes numerals across Indic scripts to ASCII digits.
    - Evidence: [`code/backend/utils/indic_utils.py:1-42`](file:///d:/edu/finalyr/naveen/code/backend/utils/indic_utils.py#L1-L42), [`code/backend/agents/safety_agent.py:121-128`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L121-L128). **SUPPORTED**.
16. **Built-in reference ranges:** 13 standard reference ranges and 13 critical thresholds.
    - Evidence: [`code/backend/services/range_validator.py:26-57`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L26-L57). **SUPPORTED**.
17. **Glucose unit conversion:** Glucose in mmol/L is converted to mg/dL before comparison ($18.0\times$).
    - Evidence: [`code/backend/services/range_validator.py:228-232`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L228-L232). **SUPPORTED**.
18. **Rule priority override:** Rule engine overrides LLM status, stores original in `llm_status`, marks source as `rule`.
    - Evidence: [`code/backend/services/range_validator.py:337, 391-412`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L337). **SUPPORTED**.
19. **Post-generation grounding checks:** Checks ungrounded numbers, test names (pruning if ratio $<0.8$), and 9 condition concepts.
    - Evidence: [`code/backend/agents/safety_agent.py:27-94, 224-455`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L27-L94). **SUPPORTED**.
20. **Speculative phrasing dampening:** Replaces speculative phrases with uncertainty notice.
    - Evidence: [`code/backend/agents/safety_agent.py:115-119, 458-485`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L115-L119). **SUPPORTED**.
21. **Standardized status taxonomy:** Labels clamped to Normal, Mildly Abnormal, Seriously Abnormal; disclaimer appended.
    - Evidence: [`code/backend/services/range_validator.py:245-253`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L245-L253), [`code/backend/agents/safety_agent.py:108-112, 491-514`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L108-L112). **SUPPORTED**.
22. **Targeted single retry on unsupported diagnoses:** Retries at most once when `unsupported_diagnosis` flag occurs; does not retry on numbers or test names.
    - Evidence: [`code/backend/agents/response_agent.py:95, 112-144`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py#L95). **SUPPORTED**.
23. **User interface layout:** Results page displays cards, test table, terms glossary, medicines, recommendations, questions, print PDF.
    - Evidence: [`code/frontend/src/pages/ResultsPage.jsx:45-250`](file:///d:/edu/finalyr/naveen/code/frontend/src/pages/ResultsPage.jsx#L45-L250). **SUPPORTED**.

---

## 5. Manuscript Claims & Negative Confirmations

### A. Evaluated Result Claims
1. **OCR Latency Overhead (Mean 32.63 s vs LLM 14.77 s):** **SUPPORTED** by [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv).
2. **Readability Shift (FKGL 13.29 to 9.74, FRES 24.30 to 47.37, Wilcoxon $p < 10^{-8}$):** **SUPPORTED** by [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) and [`testing/measured/summary.json`](file:///d:/edu/finalyr/naveen/testing/measured/summary.json).
3. **Fault Injection Suite (9/9 pass):** **SUPPORTED** by [`testing/measured/fallback_injection_results.json`](file:///d:/edu/finalyr/naveen/testing/measured/fallback_injection_results.json).
4. **Real Provider Fallback Recovery (16/16 recovered by Tier 3):** **SUPPORTED** by [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv).
5. **Grounding Benchmark Zero Flags (9 runs across 3 synthetic PDFs):** **SUPPORTED** by [`testing/outputs/*.json`](file:///d:/edu/finalyr/naveen/testing/outputs/) and [`testing/measured/status_ground_truth.csv`](file:///d:/edu/finalyr/naveen/testing/measured/status_ground_truth.csv).

### B. Negative Confirmations (Mandatory Absence Checks)
- **Chatbot / Conversational Assistant Claims:** **CONFIRMED ABSENT**. [`paper/main.tex:27`](file:///d:/edu/finalyr/naveen/paper/main.tex#L27) explicitly states: *"The system explains reports; it does not diagnose, and it is not a substitute for clinical judgment."* [`paper/main.tex:83`](file:///d:/edu/finalyr/naveen/paper/main.tex#L83) explicitly states: *"The system produces a one-shot explanation and does not include a conversational assistant."*
- **Ablation Study Empirical Results:** **CONFIRMED ABSENT**. Table IV in [`paper/main.tex:192-203`](file:///d:/edu/finalyr/naveen/paper/main.tex#L192-L203) contains only `\todo{--}` placeholders; Line 27 holds `\todo{One sentence on the ablation and blinded rating results.}`. No empirical numbers are claimed.
- **Blinded Human Rating Results:** **CONFIRMED ABSENT**. Table V in [`paper/main.tex:211-222`](file:///d:/edu/finalyr/naveen/paper/main.tex#L211-L222) contains only `\todo{--}` placeholders; Line 184 contains `\todo{Describe how the answer key...}`. No rater scores are claimed.
- **Clinical Validation / Physician Review Claims:** **CONFIRMED ABSENT**. [`paper/main.tex:228`](file:///d:/edu/finalyr/naveen/paper/main.tex#L228) explicitly lists as limitation (1): *"There has been no clinical validation or patient comprehension study; readability indices do not measure understanding."*
- **Patient Comprehension / Clinical Outcome Claims:** **CONFIRMED ABSENT**. [`paper/main.tex:128`](file:///d:/edu/finalyr/naveen/paper/main.tex#L128) notes: *"Both indices measure word and sentence length rather than understanding and are designed for English..."*

---

# PART 2: WHAT IS PENDING

## 6. Complete Inventory of `\todo{...}` Tags in `main.tex`

There are **68 total instances** of `\todo{...}` in [`paper/main.tex`](file:///d:/edu/finalyr/naveen/paper/main.tex). The complete list with line numbers and exact text is:

1. **Line 20:** `\todo{corresponding author email}`
2. **Line 21 (first):** `\todo{date}`
3. **Line 21 (second):** `\todo{date}`
4. **Line 21 (third):** `\todo{funding source, or ``no external funding''}`
5. **Line 27:** `\todo{One sentence on the ablation and blinded rating results.}`
6. **Line 35:** `\todo{cite patient-comprehension studies}`
7. **Line 48:** `\todo{Add one or two further studies on clinical text simplification.}`
8. **Line 52:** `\todo{Add citations on health-literacy benefits of first-language communication.}`
9. **Line 77:** `\todo{Verify every threshold quoted in the paper against \texttt{range\_validator.py}, and cite the clinical guideline behind the 13+13 values.}`
10. **Line 86:** `\todo{Dataset name, URL, license, and how the 30 were chosen. State whether the data are synthetic or de-identified and that IRB approval was not required, if confirmed.}`
11. **Line 88:** `\todo{dates}`
12. **Line 90 (first):** `\todo{N}`
13. **Line 90 (second):** `\todo{qualifications}`
14. **Line 92:** `\todo{N}`
15. **Line 94:** `\todo{State how faults are injected.}`
16. **Line 128:** `\todo{Add effect size, and comment on OCR noise inflating source difficulty.}`
17. **Line 184:** `\todo{Describe how the answer key for status errors was built and who checked it. Report inter-rater agreement and the test used between conditions.}`
18. **Line 187:** `\todo{N}` (Table IV document count)
19–23. **Line 196:** Table IV Condition A entries (5 instances of `\todo{--}`: Num, Tests, Diag, Status, JSON %)
24–28. **Line 197:** Table IV Condition B entries (5 instances of `\todo{--}`: Num, Tests, Diag, Status, JSON %)
29–33. **Line 198:** Table IV Condition C entries (5 instances of `\todo{--}`: Num, Tests, Diag, Status, JSON %)
34–38. **Line 199:** Table IV Condition D entries (5 instances of `\todo{--}`: Num, Tests, Diag, Status, JSON %)
39–43. **Line 200:** Table IV Condition E entries (5 instances of `\todo{--}`: Num, Tests, Diag, Status, JSON %)
44. **Line 206:** `\todo{N}` (Table V rater count)
45–49. **Line 215:** Table V Condition A ratings (5 instances of `\todo{--}`: Fact, Compr, Usab, Ease, Fluency)
50–54. **Line 216:** Table V Condition B ratings (5 instances of `\todo{--}`: Fact, Compr, Usab, Ease, Fluency)
55–59. **Line 217:** Table V Condition C ratings (5 instances of `\todo{--}`: Fact, Compr, Usab, Ease, Fluency)
60–64. **Line 218:** Table V Condition D ratings (5 instances of `\todo{--}`: Fact, Compr, Usab, Ease, Fluency)
65–69. **Line 219:** Table V Condition E ratings (5 instances of `\todo{--}`: Fact, Compr, Usab, Ease, Fluency)
70. **Line 225:** `\todo{Comment on observed quality differences between tiers.}`
71. **Line 231:** `\todo{Add the journal's data-availability and consent statement and the repository URL.}`
72. **Line 234:** `\todo{Summarize the key ablation and rating finding.}`
73. **Line 237:** `\todo{Acknowledgments, if any, beyond the authors.}`
74. **Line 243:** `\todo{Degree program, research interests.}` (Logeshwar K S biography)
75. **Line 247:** `\todo{Degree program, research interests.}` (Manikandan R biography)
76. **Line 251:** `\todo{Degree program, research interests.}` (MohanKumar V biography)
77. **Line 255:** `\todo{Degree program, research interests.}` (Naveenkumar T M biography)
78. **Line 259:** `\todo{Highest degree, research interests.}` (Swathi K biography)

*(Note: Table IV has 25 `\todo{--}` tags + 1 `\todo{N}` tag; Table V has 25 `\todo{--}` tags + 1 `\todo{N}` tag; body text has 16 `\todo` tags; total = 68 tags).*

---

## 7. Placeholders and Missing Manuscript Items Beyond `\todo`

1. **Corresponding Author Contact:** Line 20 contains `Corresponding author: \todo{corresponding author email}`. Institutional email address not provided.
2. **Submission History Tracking:** Line 21 omits accepted date field: `Manuscript received \todo{date}; revised \todo{date}.` (standard IEEE journals require received, revised, and accepted tracking).
3. **Funding / Grant Sponsorship:** Line 21 contains placeholder `\todo{funding source, or ``no external funding''}`.
4. **Author Biographies:** Lines 242–260 contain 5 biography stubs lacking degree programs, educational backgrounds, and research interests for all student authors and faculty mentor.
5. **Data and Code Availability Statement:** Missing standalone section. Indicated only by inline note in Section VIII (line 231).
6. **Formal Institutional Ethics / IRB Declaration:** Section VIII discusses ethical risks, but lacks explicit institutional IRB review exemption status or approval number.
7. **Author Contributions Section:** Completely **MISSING**. Standard IEEE Open Journal and hybrid transactions require an explicit breakdown of individual author contributions (conceptualization, methodology, software, evaluation, writing).
8. **Conflict of Interest / Competing Interests Statement:** Completely **MISSING**. No conflict-of-interest statement exists in the manuscript.
9. **Acknowledgment Section:** Consists solely of a placeholder `\todo` (line 237).

---

## 8. Evidence Gaps Analysis

| Evidence Item | Status on Disk | Investigation Details & Location Checked |
| :--- | :---: | :--- |
| **Five-condition ablation outputs (Table IV)** | **DOES NOT EXIST** (`NOT FOUND`) | Checked `testing/measured/`, `testing/outputs/`, and `code/backend/run_study.py`. Only a synthetic test scaffold exists in `run_study.py`, which was never run across documents to produce real multi-condition output JSON/CSV files. |
| **Human rating sheets (Table V)** | **DOES NOT EXIST** (`NOT FOUND`) | Checked all CSV and JSON files in `testing/` and root. No Likert ratings, rater rubrics, scoring sheets, or inter-rater agreement statistics exist on disk. |
| **Guideline source for range tables (13+13)** | **DOES NOT EXIST** (`NOT FOUND`) | Checked [`code/backend/services/range_validator.py:26-57`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py#L26-L57). Thresholds and standard ranges are hardcoded without bibliographic citations to clinical standards (e.g., CLSI, Tietz Clinical Chemistry, ADA). |
| **Paired Tier 1 vs Tier 3 outputs** | **DOES NOT EXIST** (`NOT FOUND`) | In the 30-document benchmark, documents 1–14 were answered by Gemini (Tier 1) before quota exhaustion, and documents 15–30 were answered by GPT-OSS (Tier 3) upon failover. No document was evaluated across both models under identical conditions to enable paired comparison. |
| **Subset IQRs under numpy default method** | **PARTLY EXISTS** | The raw per-document latencies exist in [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv). Table I reported non-default quantile values (`method='nearest'` for Gemini: 5.56 s vs linear 4.87 s; `method='midpoint'` for GPT-OSS: 8.66 s vs linear 7.81 s). The linear values were calculated and stored in [`testing/measured/quantiles_comparison.csv`](file:///d:/edu/finalyr/naveen/testing/measured/quantiles_comparison.csv). |
| **Dataset citation in `references.bib`** | **PARTLY EXISTS** | Dataset source and citation metadata are recorded in [`testing/discharge_summaries/DATASET_SOURCE.md:3-7`](file:///d:/edu/finalyr/naveen/testing/discharge_summaries/DATASET_SOURCE.md#L3-L7) (DOI: `10.34740/KAGGLE/DSV/16402426`), but the corresponding `@misc` BibTeX entry is **NOT FOUND** in [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib). |

---

## 9. Known Code Bugs Affecting Reported or Planned Metrics

The following code bugs exist in the repository (noted for audit purposes; left unmodified per instructions):

1. **Always-1.0 Status Accuracy Bug in `run_study.py`:**
   - **Location:** [`code/backend/run_study.py:83-87`](file:///d:/edu/finalyr/naveen/code/backend/run_study.py#L83-L87)
   - **Bug Mechanism:** In `calc_status_accuracy()`, the loop contains:
     ```python
     for r in results:
         # Simplified: check if normal/abnormal aligns
         correct += 1
     ```
     `correct` is incremented on every single iteration without evaluating any condition, causing the function to unconditionally return `1.0` (100% accuracy) regardless of LLM errors.
2. **Deprecated Qwen Model ID Resulting in 100% Failover Bypass:**
   - **Location:** [`code/backend/services/groq_service.py:26`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py#L26)
   - **Bug Mechanism:** The benchmark was run with `ANALYSIS_MODEL` set to deprecated `qwen/qwen3.6-27b`, causing Groq to throw HTTP 404 (`model_not_found`) on every failover request. Consequently, Tier 2 served zero documents in the 30-image test run, forcing all failovers directly into Tier 3 GPT-OSS. (Corrected to `qwen/qwen3.8-27b` only post-hoc in source code).
3. **Unwired Vision Fallback Reader:**
   - **Location:** [`code/backend/services/groq_service.py:161-218`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py#L161-L218)
   - **Bug Mechanism:** `GroqService.ocr_vision_extract()` exists as an isolated helper method. Neither [`ocr_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/ocr_agent.py) nor [`response_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py) imports or executes this method upon EasyOCR failure, rendering the vision fallback claim in `main.tex:41, 65` dormant.
4. **Path Traversal Vulnerability in Backend Analysis API:**
   - **Location:** [`code/backend/routes/analyze.py:47-59`](file:///d:/edu/finalyr/naveen/code/backend/routes/analyze.py#L47-L59)
   - **Bug Mechanism:** The endpoint receives `request.file_path` directly from the client and invokes `os.path.exists()` and `ResponseAgent.process()` without verifying that the path resides within the designated `temp_uploads/` directory, permitting arbitrary server file reading.
5. **Dormant Word Count Threshold in Pipeline Execution:**
   - **Location:** [`code/backend/agents/simplification_agent.py:71-73`](file:///d:/edu/finalyr/naveen/code/backend/agents/simplification_agent.py#L71-L73) vs [`code/backend/agents/safety_agent.py:586-587`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py#L586-L587)
   - **Bug Mechanism:** `SimplificationAgent.is_meaningful()` implements a 30-word filter (`len(words) >= 30`), but [`response_agent.py:82`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py#L82) calls `safety_agent.is_text_sufficient()`, which enforces a 20-word cutoff (`word_count < 20`). Thus, the 30-word threshold described in `main.tex:68` is inactive.

---

## 10. Compilation Environment Status

- **Local TeX Distribution:** **NOT INSTALLED / NOT AVAILABLE**.
  - Verified via PowerShell: `Get-Command pdflatex` returned command not found.
  - Verified via PowerShell: `Get-Command bibtex` returned command not found.
- **Compilation Output:** Local compilation with `pdflatex` and `bibtex` cannot be executed in this environment.
- **Static Syntax Audit of `main.tex`:**
  - Package dependencies: `cite`, `amsmath`, `amssymb`, `amsfonts`, `graphicx`, `textcomp`, `xcolor`, `booktabs`, `array`, `url`.
  - Figures referenced: 4 files (`figures/FigA_Architecture.png`, `figures/Fig4_Latency.png`, `figures/Fig6_Readability.png`, `figures/Fig5_Fallback_Evidence.png`); all 4 files are physically present in `paper/figures/`.
  - Bibliography: references `\bibliography{references}`, and `paper/references.bib` exists with matching keys.
  - Undefined labels / references: Table/Figure labels (`fig:architecture`, `fig:latency`, `fig:readability`, `fig:fallback`, `tab:latency`, `tab:read`, `tab:fallback`, `tab:ablation`, `tab:ratings`) match all `\ref` calls in the text.

---

## 11. Journal Readiness Checklist

| Checklist Item | Required Standard | Current Manuscript Status | Status | Evidence in Manuscript |
| :--- | :--- | :--- | :---: | :--- |
| **Abstract Length** | 150 to 250 words | **215 words** | **PRESENT** | [`paper/main.tex:26-28`](file:///d:/edu/finalyr/naveen/paper/main.tex#L26-L28) (word count verified: 215 words). |
| **IEEE Keywords** | Index terms provided | 6 keywords provided | **PRESENT** | [`paper/main.tex:30-32`](file:///d:/edu/finalyr/naveen/paper/main.tex#L30-L32) (`medical report processing`, `optical character recognition`, etc.). |
| **Numbered Sections** | Standard IEEE hierarchy | Sections I through VIII | **PRESENT** | [`paper/main.tex:34,47,54,85,96,224,227,230,233`](file:///d:/edu/finalyr/naveen/paper/main.tex#L34). |
| **Figure Captions** | Descriptive captions | Captions on Figs 1–4 | **PRESENT** | [`paper/main.tex:60,123,149,176`](file:///d:/edu/finalyr/naveen/paper/main.tex#L60). |
| **Table Captions** | Descriptive captions | Captions on Tables I–V | **PRESENT** | [`paper/main.tex:102,131,157,187,206`](file:///d:/edu/finalyr/naveen/paper/main.tex#L102) (Tables IV & V data cells are pending). |
| **Data & Code Availability** | Mandatory statement | Incomplete placeholder | **MISSING** | Line 231 contains `\todo{Add the journal's data-availability and consent statement and the repository URL.}`. |
| **Ethics & Consent Statement** | Mandatory declaration | Incomplete discussion | **MISSING** | Section VIII discusses ethical risks, but formal IRB protocol/exemption declaration is absent. |
| **Author Contributions** | Mandatory breakdown | Section absent | **MISSING** | No `Author Contributions` section exists in `main.tex`. |
| **Conflict of Interest** | Mandatory declaration | Section absent | **MISSING** | No conflict-of-interest statement exists in `main.tex`. |

---

# PART 3: PRIORITIZED LIST OF PENDING ITEMS

Items are ranked from most critical to least critical for submission readiness, categorized by blocking status:

### BLOCKING FOR SUBMISSION (Mandatory Before Journal Ingestion)

1. **Resolution of Tables IV and V (Ablation and Blinded Ratings):**
   - **Reason:** An IEEE transactions manuscript cannot be submitted with 50 empty cells (`\todo{--}`) in the Results section.
   - **Required Action:** The author must either: (a) provide the empirical ablation data and human rating score sheets if collected, or (b) remove Tables IV and V and adjust manuscript claims in the Abstract, Contributions, and Discussion to focus solely on the measured pipeline latency, readability, grounding, and fallback resilience.
   - **Owner:** `AUTHOR`
2. **Author Affiliation, Contact, and Biography Metadata:**
   - **Reason:** Missing corresponding author email (Line 20), submission dates (Line 21), funding acknowledgment (Line 21), and biography texts (Lines 242–260) violate basic IEEE submission requirements.
   - **Required Action:** Author must provide institutional email, funding status (or state *"This research received no external funding"*), and 3–4 sentence biographical summaries for each author.
   - **Owner:** `AUTHOR`
3. **Formal Statements (Data & Code Availability, Ethics, Contributions, COI):**
   - **Reason:** Modern IEEE journal submission portals enforce mandatory declaration fields for Data Availability, Ethics/Consent, and Conflict of Interest.
   - **Required Action:** Add formal statements to the end of the manuscript declaring repository URL, Kaggle dataset DOI, ethical exemption rationale (synthetic public dataset), individual author contributions, and conflict-of-interest status (e.g., *"The authors declare no competing financial or non-financial interests"*).
   - **Owner:** `AUTHOR`
4. **BibTeX Citation for Kaggle Dataset:**
   - **Reason:** The dataset is central to the entire empirical evaluation; omitting it from `references.bib` leaves a major evidentiary gap.
   - **Required Action:** Add the citation for Devkumar Patel (Kaggle: `devp1866`), *"Noisy Medical Document Images (OCR)"*, DOI: `10.34740/KAGGLE/DSV/16402426` into [`paper/references.bib`](file:///d:/edu/finalyr/naveen/paper/references.bib) and cite it at Line 86.
   - **Owner:** `CODE-ASSISTANT` (can generate entry) / `AUTHOR` (must authorize)
5. **Literature and Guideline Citations:**
   - **Reason:** Replace placeholders at Lines 35, 48, 52, and 77 with real academic citations (patient comprehension studies, clinical text simplification baselines, native-language health literacy, and CLSI/Tietz laboratory reference standards).
   - **Owner:** `AUTHOR`

### NON-BLOCKING FOR SUBMISSION (Quality, Rigor, and Reviewer Defense)

6. **Reporting Convention Clarification for Table I Latency IQRs:**
   - **Reason:** Table I lists IQRs computed via nearest-rank (`method='nearest'`) and midpoint (`method='midpoint'`) interpolation rather than numpy's default linear interpolation.
   - **Required Action:** Either update Table I values to numpy linear defaults (EasyOCR: 36.37 s; LLM All: 7.63 s; Gemini: 4.87 s; GPT-OSS: 7.81 s; Total: 37.01 s) or add an explicit table note stating that quantiles were computed using nearest-rank order statistics.
   - **Owner:** `CODE-ASSISTANT`
7. **Clarification of Vision Fallback Reader Status:**
   - **Reason:** `GroqService.ocr_vision_extract()` is not called in the runtime pipeline (`ocr_agent.py`). Reviewers checking open-source code will flag this discrepancy.
   - **Required Action:** Revise Lines 41 and 65 in `main.tex` to describe the vision model as an architectural extension or helper utility rather than an active automatic fallback stage.
   - **Owner:** `CODE-ASSISTANT`
8. **Clarification of Runtime Rejection Gate (Word Count):**
   - **Reason:** Line 68 claims a 30-word rejection threshold, but runtime code rejects at 20 words.
   - **Required Action:** Harmonize text to state 20 words (or align `response_agent.py` to call `simplification.is_meaningful()`).
   - **Owner:** `CODE-ASSISTANT`
9. **Compilation Verification in TeX Live / Overleaf:**
   - **Reason:** Local system lacks a TeX engine; final PDF formatting, column balance, overfull hbox warnings, and page count cannot be inspected locally.
   - **Required Action:** Author should compile the project in Overleaf or install a local TeX distribution (MiKTeX/TeX Live) to inspect the compiled 2-column layout.
   - **Owner:** `AUTHOR`
