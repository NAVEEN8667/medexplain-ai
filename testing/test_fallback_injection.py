"""
test_fallback_injection.py - Automated Fault Injection Testing for Multi-Tier LLM Cascade

Patches ONLY the network client layer (Google GenAI Models.generate_content and
Groq Completions.create) with realistic errors or canned real data.
Executes ResponseAgent and FastAPI /api/analyze without modifying service or cascade logic.
"""

import os
import sys
import json
import time
import shutil
import asyncio
from pathlib import Path
from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient

# Ensure backend imports work
BACKEND_DIR = Path(__file__).resolve().parent.parent / "code" / "backend"
REPO_ROOT = BACKEND_DIR.parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from agents.response_agent import ResponseAgent
from main import app
import google.genai.models
import groq.resources.chat.completions

MEASURED_DIR = REPO_ROOT / "testing" / "measured"
AI_SAMPLE_PATH = MEASURED_DIR / "ai" / "med_doc_discharge_summary_200328_noisy.json"
TEST_PDF_PATH = REPO_ROOT / "test_report.pdf"
RESULTS_JSON_PATH = MEASURED_DIR / "fallback_injection_results.json"

# Load canned real AI JSON
with open(AI_SAMPLE_PATH, "r", encoding="utf-8") as f:
    CANNED_AI_DATA = json.load(f)
CANNED_JSON_STR = json.dumps(CANNED_AI_DATA)


class MockGeminiResponse:
    def __init__(self, text: str):
        self.text = text


class MockDelta:
    def __init__(self, content: str):
        self.content = content


class MockChoice:
    def __init__(self, delta: MockDelta):
        self.delta = delta


class MockChunk:
    def __init__(self, text: str):
        self.choices = [MockChoice(MockDelta(text))]


def make_groq_stream(text: str):
    return [MockChunk(text)]


async def run_scenario_agent(scenario_idx: int, gemini_side_effect, qwen_side_effect, gpt_side_effect):
    """
    Executes ResponseAgent on test_report.pdf under injected network client faults.
    Returns (actual_tier, call_counts, elapsed_s, success, error_message).
    """
    call_counts = {"gemini": 0, "qwen": 0, "gpt-oss": 0}
    actual_tier = "none"

    def mock_generate_content(*args, **kwargs):
        call_counts["gemini"] += 1
        nonlocal actual_tier
        if isinstance(gemini_side_effect, Exception):
            raise gemini_side_effect
        if callable(gemini_side_effect):
            res = gemini_side_effect(*args, **kwargs)
            actual_tier = "gemini"
            return res
        actual_tier = "gemini"
        return gemini_side_effect

    def mock_create(*args, **kwargs):
        nonlocal actual_tier
        model = kwargs.get("model", "")
        if "qwen" in model.lower():
            call_counts["qwen"] += 1
            if isinstance(qwen_side_effect, Exception):
                raise qwen_side_effect
            if callable(qwen_side_effect):
                res = qwen_side_effect(*args, **kwargs)
                actual_tier = "qwen"
                return res
            actual_tier = "qwen"
            return qwen_side_effect
        else:
            call_counts["gpt-oss"] += 1
            if isinstance(gpt_side_effect, Exception):
                raise gpt_side_effect
            if callable(gpt_side_effect):
                res = gpt_side_effect(*args, **kwargs)
                actual_tier = "gpt-oss"
                return res
            actual_tier = "gpt-oss"
            return gpt_side_effect

    with patch.object(google.genai.models.Models, "generate_content", side_effect=mock_generate_content), \
         patch.object(groq.resources.chat.completions.Completions, "create", side_effect=mock_create):
        
        agent = ResponseAgent()
        t0 = time.perf_counter()
        try:
            res = await agent.process(
                file_path=str(TEST_PDF_PATH),
                filename="test_report.pdf",
                language="English"
            )
            elapsed = time.perf_counter() - t0
            return actual_tier, call_counts, elapsed, True, ""
        except Exception as exc:
            elapsed = time.perf_counter() - t0
            return "none", call_counts, elapsed, False, str(exc)


def run_scenario_endpoint(gemini_side_effect, qwen_side_effect, gpt_side_effect):
    """
    Executes POST /api/analyze via FastAPI TestClient when all tiers fail.
    Verifies that the endpoint handles it with clean HTTP error response.
    """
    call_counts = {"gemini": 0, "qwen": 0, "gpt-oss": 0}

    def mock_generate_content(*args, **kwargs):
        call_counts["gemini"] += 1
        raise gemini_side_effect

    def mock_create(*args, **kwargs):
        model = kwargs.get("model", "")
        if "qwen" in model.lower():
            call_counts["qwen"] += 1
            raise qwen_side_effect
        else:
            call_counts["gpt-oss"] += 1
            raise gpt_side_effect

    # Copy test_report.pdf to a temp path that won't destroy the original
    temp_dir = Path("./temp_uploads")
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_file = temp_dir / "temp_test_report.pdf"
    shutil.copyfile(TEST_PDF_PATH, temp_file)

    with patch.object(google.genai.models.Models, "generate_content", side_effect=mock_generate_content), \
         patch.object(groq.resources.chat.completions.Completions, "create", side_effect=mock_create):
        
        client = TestClient(app)
        t0 = time.perf_counter()
        resp = client.post(
            "/api/analyze",
            json={
                "file_path": str(temp_file),
                "filename": "temp_test_report.pdf",
                "language": "English",
            }
        )
        elapsed = time.perf_counter() - t0

    is_clean_error = resp.status_code in (500, 422, 503) and "detail" in resp.json()
    return "none", call_counts, elapsed, is_clean_error, resp.status_code, resp.json().get("detail", "")


async def run_all_scenarios():
    print("=" * 80)
    print("Starting Automated Fault-Injection Tests (9 Scenarios)")
    print("=" * 80)

    results = []

    # Scenario 1: No injected failure (all mocked clients succeed)
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        1,
        gemini_side_effect=MockGeminiResponse(CANNED_JSON_STR),
        qwen_side_effect=make_groq_stream(CANNED_JSON_STR),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "gemini") and ok and (counts["gemini"] >= 1 and counts["qwen"] == 0 and counts["gpt-oss"] == 0)
    results.append({
        "scenario": 1,
        "name": "No injected failure (Gemini succeeds)",
        "expected_tier": "gemini",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Gemini answered directly without fallback"
    })

    # Scenario 2: Gemini raises 503 UNAVAILABLE
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        2,
        gemini_side_effect=Exception("503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand.'}}"),
        qwen_side_effect=make_groq_stream(CANNED_JSON_STR),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "qwen") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] == 0)
    results.append({
        "scenario": 2,
        "name": "Gemini 503 UNAVAILABLE -> Qwen fallback",
        "expected_tier": "qwen",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Failed over cleanly from Gemini to Qwen"
    })

    # Scenario 3: Gemini raises 429 RESOURCE_EXHAUSTED
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        3,
        gemini_side_effect=Exception("429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20'}}"),
        qwen_side_effect=make_groq_stream(CANNED_JSON_STR),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "qwen") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] == 0)
    results.append({
        "scenario": 3,
        "name": "Gemini 429 RESOURCE_EXHAUSTED -> Qwen fallback",
        "expected_tier": "qwen",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Failed over cleanly on quota exhaustion to Qwen"
    })

    # Scenario 4: Gemini raises a timeout
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        4,
        gemini_side_effect=TimeoutError("Request timed out after 30.0s"),
        qwen_side_effect=make_groq_stream(CANNED_JSON_STR),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "qwen") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] == 0)
    results.append({
        "scenario": 4,
        "name": "Gemini TimeoutError -> Qwen fallback",
        "expected_tier": "qwen",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Failed over cleanly on timeout to Qwen"
    })

    # Scenario 5: Gemini returns invalid or empty JSON
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        5,
        gemini_side_effect=MockGeminiResponse("Malformed Non-JSON String"),
        qwen_side_effect=make_groq_stream(CANNED_JSON_STR),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "qwen") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] == 0)
    results.append({
        "scenario": 5,
        "name": "Gemini invalid JSON -> Qwen fallback",
        "expected_tier": "qwen",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Failed over cleanly on non-JSON response to Qwen"
    })

    # Scenario 6: Gemini 503 + Qwen 404 (the real failure seen in the 30-image run)
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        6,
        gemini_side_effect=Exception("503 UNAVAILABLE. {'error': {'code': 503, 'message': 'High demand.'}}"),
        qwen_side_effect=Exception("Error code: 404 - {'error': {'message': 'The model `qwen/qwen3.6-27b` does not exist', 'code': 'model_not_found'}}"),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "gpt-oss") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] >= 1)
    results.append({
        "scenario": 6,
        "name": "Gemini 503 + Qwen 404 -> GPT-OSS fallback",
        "expected_tier": "gpt-oss",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Simulated exact production failure; recovered at Tier 3 GPT-OSS"
    })

    # Scenario 7: Gemini 503 + Qwen 429
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        7,
        gemini_side_effect=Exception("503 UNAVAILABLE. {'error': {'code': 503, 'message': 'High demand.'}}"),
        qwen_side_effect=Exception("Error code: 429 - {'error': {'message': 'Rate limit reached for model `qwen/qwen3.8-27b`'}}"),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "gpt-oss") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] >= 1)
    results.append({
        "scenario": 7,
        "name": "Gemini 503 + Qwen 429 -> GPT-OSS fallback",
        "expected_tier": "gpt-oss",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Failed over cleanly through Qwen rate limit to GPT-OSS"
    })

    # Scenario 8: Gemini + Qwen fail, GPT-OSS answers
    t_act, counts, elapsed, ok, err = await run_scenario_agent(
        8,
        gemini_side_effect=Exception("Gemini server error 500"),
        qwen_side_effect=Exception("Groq server error 500"),
        gpt_side_effect=make_groq_stream(CANNED_JSON_STR),
    )
    passed = (t_act == "gpt-oss") and ok and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] >= 1)
    results.append({
        "scenario": 8,
        "name": "Gemini 500 + Qwen 500 -> GPT-OSS fallback",
        "expected_tier": "gpt-oss",
        "actual_tier": t_act,
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": "Failed over cleanly on server errors to GPT-OSS"
    })

    # Scenario 9: All three tiers fail, and the /api/analyze endpoint returns clean error response
    t_act, counts, elapsed, is_clean, status_code, err_detail = run_scenario_endpoint(
        gemini_side_effect=Exception("Gemini 503 UNAVAILABLE"),
        qwen_side_effect=Exception("Groq Qwen 500 ERROR"),
        gpt_side_effect=Exception("Groq GPT-OSS 500 ERROR"),
    )
    passed = (status_code == 500) and is_clean and (counts["gemini"] >= 1 and counts["qwen"] >= 1 and counts["gpt-oss"] >= 1)
    results.append({
        "scenario": 9,
        "name": "All three tiers fail -> /api/analyze clean error",
        "expected_tier": "none (HTTP 500)",
        "actual_tier": f"HTTP {status_code}",
        "calls": counts,
        "latency_s": round(elapsed, 4),
        "status": "PASS" if passed else "FAIL",
        "detail": f"FastAPI returned clean error response: status {status_code}, detail: {err_detail[:60]}..."
    })

    # Save to JSON
    with open(RESULTS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Print Table 1: Injected Fallback Results
    print("\n" + "=" * 105)
    print("TABLE 1: INJECTED FAULT SCENARIO PASS/FAIL RESULTS")
    print("=" * 105)
    header = f"{'#':<3} | {'Scenario Name':<42} | {'Expected':<12} | {'Actual':<12} | {'Calls (G/Q/O)':<15} | {'Latency':<8} | {'Status'}"
    print(header)
    print("-" * 105)
    for r in results:
        calls_str = f"{r['calls']['gemini']}/{r['calls']['qwen']}/{r['calls']['gpt-oss']}"
        print(f"{r['scenario']:<3} | {r['name']:<42} | {r['expected_tier']:<12} | {r['actual_tier']:<12} | {calls_str:<15} | {r['latency_s']:>6.2f}s | {r['status']}")
    print("=" * 105)

    # Print Table 2: Real Fallback Events from CSV
    real_csv = MEASURED_DIR / "real_fallback_events.csv"
    if real_csv.exists():
        import csv
        events = list(csv.DictReader(open(real_csv, encoding="utf-8")))
        print("\n" + "=" * 125)
        print("TABLE 2: REAL PRODUCTION FALLBACK EVENTS (FROM 30-IMAGE MEASUREMENT RUN)")
        print("=" * 125)
        h2 = f"{'Doc Filename':<44} | {'Timestamp':<24} | {'Gemini Code':<11} | {'Tier Answered':<13} | {'Recovered'}"
        print(h2)
        print("-" * 125)
        for ev in events:
            print(f"{ev['filename']:<44} | {ev['timestamp']:<24} | {ev['gemini_error_code']:<11} | {ev['tier_answered']:<13} | {ev['recovered']}")
        print("=" * 125)


if __name__ == "__main__":
    asyncio.run(run_all_scenarios())
