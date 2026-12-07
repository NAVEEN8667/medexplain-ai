# Figures and tables: exact evidence specification

## Included in the revised source

- **Fig. 1: processing order.** A compact vector/text diagram is embedded in `main.tex`. Its source is `code/backend/agents/response_agent.py`, with extraction details in the parser/OCR agents and cascade details in the two service files. It explicitly distinguishes the production retry path from the single-pass measurement harness.
- **Table I: generation settings.** Direct constants from `code/backend/services/gemini_service.py` and `groq_service.py`. These are present-source defaults, not a claim that historical configuration was archived.
- **Table II: stage timings.** All 30 rows of `testing/measured/latency_readability.csv`, columns `ocr_s`, `clean_s`, `llm_s`, `total_s`. Sample SD uses n−1. Quartiles use interpolation at (n−1)p. Cleaning precision is milliseconds. Do not label `total_s` as complete end-to-end time.
- **Table III: readability.** Same CSV, columns `fkgl_orig`, `fkgl_ai`, `fres_orig`, `fres_ai`; differences are output minus source by `filename`. Do not pair different documents or compare independent distributions as though paired.
- **Table IV: routing cases.** Nine objects in `testing/measured/fallback_injection_results.json`, fields `scenario`, `name`, `actual_tier`, and `status`. Distinguish a passing error assertion from an explanation returned.

## Recommended additional plots

| Plot | Exact source and construction | Interpretation limits |
|---|---|---|
| Paired readability trajectories | `testing/measured/latency_readability.csv`: two panels; connect `fkgl_orig` to `fkgl_ai` and `fres_orig` to `fres_ai` within each filename; show all 30 lines, with mean/SD in the caption | Source text is raw OCR; generated text is a subset of response fields. No patient comprehension claim. |
| Stage-time dot plots | Same CSV: plot `ocr_s` and `llm_s` separately by row; optionally mark `tier` as categorical shape and overlay median/IQR | LLM time includes preceding unsuccessful routes. Serving-tier subsets have different documents and are not a controlled model comparison. |
| Request chronology | Same CSV's row order joined on `filename` to `testing/measured/real_fallback_events_v2.csv`; use `gemini_error_code`, serving tier, and recorded timestamp; preserve requests without errors | Do not place all 16 events consecutively or call account quota errors provider-wide outages. Confirm timestamp timezone before publication. |
| Grounding evidence by evaluation set | `testing/measured/ai/*.json` and `testing/outputs/*.json`: unwrap `data` where present; aggregate `hallucination_counts` and separately count affected documents | 30 discharge outputs: 7 condition flags in 5 documents. Nine panel runs: 0 counters. Detector counts are not clinician judgments. Missing counters must not be treated as observed zero. |
| Selected retry transitions | `testing/measured/real_retry_results.json`: per filename, lengths of `flags_before` and `flags_after`, with `retry_count` | One initially clean case; four retried, one fully cleared, three retained flags. Selected set, not an overall success-rate estimate. |
| Binary status confusion matrices | `testing/measured/status_ground_truth.csv`: expected label versus `llm_status` and `final_status`, collapsing both abnormal classes | n=14: model matrix [[2,0],[2,10]], final [[2,0],[0,12]], rows/columns Normal then Abnormal. Internal supplied labels, not an independent clinical benchmark. |
| Repeat OCR timings | `testing/measured/ocr_repeat.csv`, preserve image identity and pass/order columns; reference `benchmark_ocr_repeat.py` for sampling | Ten repeatedly measured images are not 30 independent documents. Do not combine with the main timing distribution as equivalent samples. |

## Figures that need new data

OCR character/word error rates need reference transcriptions. Human comprehension, translation quality, clinical factuality, and comparative model performance need new annotation or experiments. Do not create these plots from illustrative values.

## Excluded legacy figures

`code/backend/generate_fig4.py` and `generate_fig6.py` contain hard-coded ten-document arrays, and `generate_fig5.py` hard-codes 20 observations per scenario. Those arrays are not the 30-row saved evaluation and have no linked per-run evidence establishing the claimed sample sizes. The revised manuscript does not use them. Earlier `figures/final` images are also not reused where labels or captions conflict with the corrected scope.
