# Table 4: Injected-Fault Test Scenarios and Cascading Failover Verification

| Scenario | Expected Tier | Actual Tier | Status |
|---|---|---|---|
| Scenario 1: No injected failure (Gemini succeeds) | gemini | gemini | **PASS** |
| Scenario 2: Gemini 503 UNAVAILABLE -> Qwen fallback | qwen | qwen | **PASS** |
| Scenario 3: Gemini 429 RESOURCE_EXHAUSTED -> Qwen fallback | qwen | qwen | **PASS** |
| Scenario 4: Gemini TimeoutError -> Qwen fallback | qwen | qwen | **PASS** |
| Scenario 5: Gemini invalid JSON -> Qwen fallback | qwen | qwen | **PASS** |
| Scenario 6: Gemini 503 + Qwen 404 -> GPT-OSS fallback | gpt-oss | gpt-oss | **PASS** |
| Scenario 7: Gemini 503 + Qwen 429 -> GPT-OSS fallback | gpt-oss | gpt-oss | **PASS** |
| Scenario 8: Gemini 500 + Qwen 500 -> GPT-OSS fallback | gpt-oss | gpt-oss | **PASS** |
| Scenario 9: All three tiers fail -> /api/analyze clean error | none (HTTP 500) | HTTP 500 | **PASS** |

*Data source: `testing/measured/fallback_injection_results.json`. Executed via `testing/test_fallback_injection.py` with mock network client injection.*
