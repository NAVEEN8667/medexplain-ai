# Numeric evidence ledger

All quantitative statements in the revised paper fall into the categories below. “Recomputed” means arithmetic performed during this audit on supplied records, not a fresh clinical or cloud experiment.

| Numbers in the paper | Source | Verification status |
|---|---|---|
| 30 images, 500 local files, seed 42 | `sample_list.txt`, image directory, `measure_real.py`, CSV | Counted and seeded filename selection reproduced |
| 14 Gemini, 16 GPT-OSS, all 30 completed | CSV `tier`, `error`; saved output count | Recounted; not an uptime or patient-outcome statistic |
| 32.63, 18.51, 18.42, 36.37 seconds; remaining Table II values | CSV timing columns | Recomputed mean, sample SD, median, linear IQR; all values in `verified_metrics.json` |
| 68.8% | Sum `ocr_s` / sum `total_s` × 100 | Derived and rounded to one decimal |
| FKGL 13.29±0.74, 9.74±0.75, −3.55±0.93 | `fkgl_orig`, `fkgl_ai` | Recomputed aggregates from stored two-decimal scores |
| FRES 24.30±4.42, 47.37±5.11, +23.07±5.77 | `fres_orig`, `fres_ai` | Recomputed aggregates from stored two-decimal scores |
| 30 directional changes, W=0 | Paired CSV scores | Recomputed; one tied FKGL magnitude (3.00) occurs twice |
| FKGL p=1.73×10^-6 | Tie-adjusted rank variance, normal tail, no continuity correction | Reproduces stored summary p=1.7333066441991056e-6 using independent standard-library arithmetic |
| FRES p=1.86×10^-9 | No ties/zeros; all 30 differences share a sign | Exact extremal signed-rank probability 2/2^30; reproduces saved summary |
| 9 panel runs, 3 documents, language/repetition counts | Nine JSON filenames and `run_evaluation_test.py` | Recounted; all three counter fields checked in records |
| 7 condition flags, 5 affected discharge outputs, 0 panel flags | All 30 discharge and 9 panel JSONs | Aggregated; discharge grounding rerun reproduced seven flags |
| 5 selected retry records, 1 initially clear, 4 retried, 1 cleared, 3 residual | `real_retry_results.json` | Recounted; no new cloud generation |
| 14 labeled rows, 12 versus 14 binary agreements, 2 binary corrections and 2 other severity changes | `status_ground_truth.csv`, `status_accuracy_output.txt` | Binary arithmetic repeated; labels not independently adjudicated |
| Seven 503, nine 429, 16 intermediate 404 responses | `real_fallback_events_v2.csv`, `run.log` | Saved telemetry; not independent proof of provider-wide incidents |
| 9 mocked cases, 7 recovered injected cases, 8 returned explanations, HTTP 500 | `fallback_injection_results.json`, `test_fallback_injection.py`, `routes/analyze.py` | Recorded assertion outcomes inspected; no fresh live endpoint calls |
| 20×1024^2 byte limit; 50 characters; 20 words; 2.0 render scale; 12,000 source characters | `utils/file_utils.py`, parser/OCR/safety/simplification agents | Direct source constants |
| 2 examples; 9 JSON fields; 10 language choices; 1 retry | Prompt, JSON defaults, frontend selector, response agent | Direct source inspection |
| 13 keys in each rule dictionary; 18.0 conversion; 1.5/0.6 deviation factors; 0.8 similarity | `range_validator.py`, `safety_agent.py` | Constants inspected; key counts programmatically checked |
| Temperatures, top-p values, output caps and model-ID numerals in Table I | Gemini/Groq service files | Present code defaults verified; historical settings explicitly requested |
| Hardware, Python/library version strings | `environment.json` | Saved metadata transcribed, not independently authenticated; environment placeholder retained |
| Readability equation coefficients | Verified Kincaid report record and textstat documentation | Established metric definitions, not empirical results |
| Section/table/figure/equation numbering, citation numbers, bibliographic years/volumes/pages/DOIs/access dates | LaTeX structure and verified reference pages | Editorial or bibliographic metadata; not experiment measurements |

There is no claimed training accuracy, optimizer, epoch count, model fine-tuning result, OCR error rate, diagnostic sensitivity/specificity, or clinical improvement percentage.
