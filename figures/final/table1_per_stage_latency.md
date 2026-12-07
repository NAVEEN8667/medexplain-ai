# Table 1: Per-Stage Processing Latency (N = 30 Discharge Summaries)

| Pipeline Stage | Unit | Median | IQR (Q3 - Q1) | Min | Max |
|---|---|---|---|---|---|
| EasyOCR Text Extraction | seconds | 18.42 | 36.37 | 13.90 | 56.05 |
| Text Cleaning & Normalization | seconds | 0.00 | 0.00 | 0.00 | 0.00 |
| AI Inference (LLM) | seconds | 15.07 | 7.63 | 5.63 | 23.71 |
| Total End-to-End Pipeline | seconds | 35.86 | 37.01 | 19.54 | 76.00 |

*Data source: `testing/measured/latency_readability.csv`. Measured via `time.perf_counter()` on 30 sampled documents.*
