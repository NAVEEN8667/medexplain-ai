# Figure and Table Data Sources Audit Log

This document records the exact data provenance, generating scripts, input files, and sample sizes ($N$) for all final publication figures and tables generated in `figures/final/`. All metrics are derived directly from empirical measurements with zero invented numbers or hardcoded values.

---

## Figures Summary

| Figure | Output File | Generating Script | Input Data Files | Sample Size ($N$) | Metric Details |
|---|---|---|---|---|---|
| **Fig A** | `FigA_Architecture.png` | `plot_figA.py` | Active codebase files in `code/backend/` and `code/frontend/` | N/A (Architecture) | 10 modular pipeline stages, multi-tier cascade, retry feedback loop |
| **Fig 4** | `Fig4_Latency.png` | `plot_fig4.py` | `testing/measured/ocr_repeat.csv`<br>`testing/measured/ocr_repeat_summary.json`<br>`testing/measured/latency_readability.csv` | **(a)** $N = 30$ trials<br>**(b)** $N = 30$ runs ($n_{\text{gemini}}=14$, $n_{\text{gpt-oss}}=16$) | Medians & IQRs (strip plot & boxplots with overlaid observations) |
| **Fig 5** | `Fig5_Fallback_Evidence.png` | `plot_fig5.py` | `testing/measured/fallback_injection_results.json`<br>`testing/measured/real_fallback_events_v2.csv` | **(a)** $N = 9$ injected scenarios<br>**(b)** $N = 16$ real failover events | **(a)** Rendered Pass/Fail table<br>**(b)** Event timeline (503 vs 429) & GPT-OSS recovery |
| **Fig 6** | `Fig6_Readability.png` | `plot_fig6.py` | `testing/measured/latency_readability.csv`<br>`testing/measured/DIAGNOSIS.md` | $N = 30$ document pairs | FKGL & FRES paired trajectories, Wilcoxon signed-rank exact $p = 1.86 \times 10^{-9}$ |

---

## Detailed Data Provenance

### Figure A: System Architecture Diagram
- **Output Artifact**: [`figures/final/FigA_Architecture.png`](file:///d:/edu/finalyr/naveen/figures/final/FigA_Architecture.png)
- **Generator Script**: [`figures/final/plot_figA.py`](file:///d:/edu/finalyr/naveen/figures/final/plot_figA.py)
- **Component File Mapping**:
  1. *Document Ingestion Route*: [`code/backend/routes/upload.py`](file:///d:/edu/finalyr/naveen/code/backend/routes/upload.py), [`code/backend/routes/analyze.py`](file:///d:/edu/finalyr/naveen/code/backend/routes/analyze.py)
  2. *Text Extraction Subsystem*:
     - PyMuPDF Digital PDF: [`code/backend/agents/parser_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/parser_agent.py)
     - EasyOCR Scanned & Images: [`code/backend/agents/ocr_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/ocr_agent.py)
  3. *Text Cleaning & Normalization (12k clamp)*: [`code/backend/agents/simplification_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/simplification_agent.py)
  4. *Medical Entity Enrichment*: [`code/backend/agents/medical_entity_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/medical_entity_agent.py)
  5. *Multi-Tier Resilient LLM Cascade*:
     - Tier 1: Gemini 2.5 Flash (`gemini-2.5-flash`) -> [`code/backend/services/gemini_service.py`](file:///d:/edu/finalyr/naveen/code/backend/services/gemini_service.py)
     - Tier 2: Groq Qwen (`qwen/qwen3.8-27b`) -> [`code/backend/services/groq_service.py`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py)
     - Tier 3: Groq GPT-OSS 120b (`openai/gpt-oss-120b`) -> [`code/backend/services/groq_service.py`](file:///d:/edu/finalyr/naveen/code/backend/services/groq_service.py)
  6. *JSON Schema Validation & Repair*: [`code/backend/utils/json_utils.py`](file:///d:/edu/finalyr/naveen/code/backend/utils/json_utils.py)
  7. *Rule-Based Range Validator*: [`code/backend/services/range_validator.py`](file:///d:/edu/finalyr/naveen/code/backend/services/range_validator.py)
  8. *SafetyAgent Grounding Verification*: [`code/backend/agents/safety_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/safety_agent.py)
  9. *Targeted Single Retry Loop*: [`code/backend/agents/response_agent.py`](file:///d:/edu/finalyr/naveen/code/backend/agents/response_agent.py)
  10. *Patient Results Presentation UI*: [`code/frontend/src/pages/ResultsPage.jsx`](file:///d:/edu/finalyr/naveen/code/frontend/src/pages/ResultsPage.jsx)
- **Constraint Compliance**: Chatbot or conversational assistant components are explicitly excluded. Every single box maps directly to an active file.

---

### Figure 4: Latency Analysis
- **Output Artifact**: [`figures/final/Fig4_Latency.png`](file:///d:/edu/finalyr/naveen/figures/final/Fig4_Latency.png)
- **Generator Script**: [`figures/final/plot_fig4.py`](file:///d:/edu/finalyr/naveen/figures/final/plot_fig4.py)
- **Input Data Files**:
  1. [`testing/measured/ocr_repeat.csv`](file:///d:/edu/finalyr/naveen/testing/measured/ocr_repeat.csv) ($N = 30$ randomized repeated trials across top 10 documents, seed 42)
  2. [`testing/measured/ocr_repeat_summary.json`](file:///d:/edu/finalyr/naveen/testing/measured/ocr_repeat_summary.json) (Reader load time = 4.733 s)
  3. [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) ($N = 30$ end-to-end pipeline executions)
- **Metrics Reported**:
  - Panel (a): Strip plot of 30 repeated EasyOCR durations. Median = **14.63 s**, IQR = **1.55 s** ($Q_1 = 14.11\text{ s}, Q_3 = 15.66\text{ s}$), Range = $13.83\text{ s} - 55.95\text{ s}$. Reader load time = **4.73 s** annotated separately.
  - Panel (b): End-to-end stage latency boxplots with overlaid raw data points:
    - EasyOCR ($N = 30$): Median = **18.42 s**, IQR = **36.37 s** ($Q_1 = 15.08\text{ s}, Q_3 = 51.45\text{ s}$), Min = 13.90 s, Max = 56.05 s.
    - Tier 1: Gemini 2.5 Flash ($n = 14$): Median = **16.61 s**, IQR = **4.87 s** ($Q_1 = 14.50\text{ s}, Q_3 = 19.37\text{ s}$).
    - Tier 3: GPT-OSS 120b ($n = 16$): Median = **12.52 s**, IQR = **7.81 s** ($Q_1 = 8.94\text{ s}, Q_3 = 16.76\text{ s}$).
- **Environment Context**: Run on shared laptop CPU (Intel Core i5-13420H, 8 physical / 12 logical cores, 16 GB RAM, no GPU) using free-tier Gemini API.

---

### Figure 5: Multi-Tier Fallback Evidence
- **Output Artifact**: [`figures/final/Fig5_Fallback_Evidence.png`](file:///d:/edu/finalyr/naveen/figures/final/Fig5_Fallback_Evidence.png)
- **Generator Script**: [`figures/final/plot_fig5.py`](file:///d:/edu/finalyr/naveen/figures/final/plot_fig5.py)
- **Input Data Files**:
  1. [`testing/measured/fallback_injection_results.json`](file:///d:/edu/finalyr/naveen/testing/measured/fallback_injection_results.json) ($N = 9$ mock-injected fault scenarios)
  2. [`testing/measured/real_fallback_events_v2.csv`](file:///d:/edu/finalyr/naveen/testing/measured/real_fallback_events_v2.csv) ($N = 16$ production failover events)
- **Metrics Reported**:
  - Panel (a): Rendered Pass/Fail table of 9 synthetic fault injection scenarios (Scenario, Fault Injection Scenario, Expected Tier, Actual Tier, Verdict). 100% PASS rate. Latency and call counts omitted per instructions.
  - Panel (b): Event timeline of 16 real Gemini failures across a 21.3-minute run:
    - 7 events of `503 UNAVAILABLE` (transient upstream spikes)
    - 9 events of `429 RESOURCE_EXHAUSTED` (free-tier quota cap: 20 req/day)
    - All 16 events (100%) recovered automatically by Tier 3: GPT-OSS 120b.
- **Constraint Compliance**: Zero bar charts for success rates; strictly rendered table and chronological event stem plot.

---

### Figure 6: Readability Analysis
- **Output Artifact**: [`figures/final/Fig6_Readability.png`](file:///d:/edu/finalyr/naveen/figures/final/Fig6_Readability.png)
- **Generator Script**: [`figures/final/plot_fig6.py`](file:///d:/edu/finalyr/naveen/figures/final/plot_fig6.py)
- **Input Data Files**:
  1. [`testing/measured/latency_readability.csv`](file:///d:/edu/finalyr/naveen/testing/measured/latency_readability.csv) ($N = 30$ pairs)
  2. [`testing/measured/DIAGNOSIS.md`](file:///d:/edu/finalyr/naveen/testing/measured/DIAGNOSIS.md) (Statistical evaluation report)
- **Metrics Reported**:
  - Panel (a) FKGL: Original OCR text Median = **13.18** (IQR = 0.93) drops to AI Output Median = **9.82** (IQR = 0.64). Improvement in 30 / 30 document pairs (100%). Wilcoxon signed-rank test: $W = 0.0$, exact $p = 1.86 \times 10^{-9}$ ($2 \times 2^{-30}$).
  - Panel (b) FRES: Original OCR text Median = **23.12** (IQR = 4.97) rises to AI Output Median = **46.57** (IQR = 4.88). Improvement in 30 / 30 document pairs (100%). Wilcoxon signed-rank test: $W = 0.0$, exact $p = 1.86 \times 10^{-9}$ ($2 \times 2^{-30}$).
- **Footnote Note**: Original readability metrics were computed directly on raw OCR text extracted by EasyOCR.

---

## Publication Tables Summary

All tables are saved in both CSV and Markdown formats in `figures/final/`:

1. **Table 1: Per-Stage Latency**
   - Files: [`table1_per_stage_latency.csv`](file:///d:/edu/finalyr/naveen/figures/final/table1_per_stage_latency.csv), [`table1_per_stage_latency.md`](file:///d:/edu/finalyr/naveen/figures/final/table1_per_stage_latency.md)
   - Source: `testing/measured/latency_readability.csv` ($N = 30$)
   - Metrics: Median, IQR, Min, Max for EasyOCR, Text Cleaning, AI Inference, Total Pipeline.
2. **Table 2: Per-Tier Inference and Readability Breakdown**
   - Files: [`table2_per_tier.csv`](file:///d:/edu/finalyr/naveen/figures/final/table2_per_tier.csv), [`table2_per_tier.md`](file:///d:/edu/finalyr/naveen/figures/final/table2_per_tier.md)
   - Source: `testing/measured/latency_readability.csv` (Gemini $n = 14$, GPT-OSS $n = 16$)
   - Metrics: $n$, Median, IQR for `llm_s`, `fkgl_ai`, `fres_ai`, `fkgl_orig`, `fres_orig`.
3. **Table 3: Grounding and Safety Validation Counts**
   - Files: [`table3_grounding.csv`](file:///d:/edu/finalyr/naveen/figures/final/table3_grounding.csv), [`table3_grounding.md`](file:///d:/edu/finalyr/naveen/figures/final/table3_grounding.md)
   - Source: `testing/measured/ai/*.json` ($N = 30$)
   - Metrics: Unsupported numbers ($0$), invented tests ($0$), unsupported diagnoses ($7$ instances across $5$ documents).
4. **Table 4: Injected-Fault Cascading Test Suite**
   - Files: [`table4_injected_fault.csv`](file:///d:/edu/finalyr/naveen/figures/final/table4_injected_fault.csv), [`table4_injected_fault.md`](file:///d:/edu/finalyr/naveen/figures/final/table4_injected_fault.md) (also mirrored as `table4_fault_injection.*`)
   - Source: `testing/measured/fallback_injection_results.json` ($N = 9$)
   - Metrics: Scenario, Expected Tier, Actual Tier, Status (PASS/FAIL).
