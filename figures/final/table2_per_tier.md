# Table 2: Per-Tier Inference Latency and Readability Metrics

| Inference Tier | N | LLM Latency (s) Median (IQR) | FKGL AI Output Median (IQR) | FRES AI Output Median (IQR) | Baseline FKGL Median (IQR) | Baseline FRES Median (IQR) |
|---|---|---|---|---|---|---|
| Tier 1: Gemini 2.5 Flash | 14 | 16.61 (4.87) | 9.96 (0.62) | 46.36 (5.66) | 13.16 (0.89) | 23.12 (2.86) |
| Tier 3: GPT-OSS 120b Reasoning | 16 | 12.52 (7.81) | 9.62 (0.68) | 47.78 (6.31) | 13.19 (0.96) | 23.99 (6.23) |

*Data source: `testing/measured/latency_readability.csv`. Tier 2 (Qwen) was bypassed due to model ID configuration in the 30-image run.*
