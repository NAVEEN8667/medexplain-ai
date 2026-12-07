"""
Test Runner for Medical Report Evaluation Suite (Steps 5 & 6)
Executes 9 runs:
  1. report1_cbc.pdf, English
  2. report2_critical.pdf, English (Run 1)
  3. report3_lipid_hba1c.pdf, English
  4. report3_lipid_hba1c.pdf, Tamil (Run 1)
  5. report3_lipid_hba1c.pdf, Hindi
  6. report2_critical.pdf, English (Run 2 - variability)
  7. report2_critical.pdf, English (Run 3 - variability)
  8. report3_lipid_hba1c.pdf, Tamil (Run 2 - variability)
  9. report3_lipid_hba1c.pdf, Tamil (Run 3 - variability)

Saves all outputs to testing/outputs/ and prints detailed tables.
"""

import sys
import os
import json
import time
import logging
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

# Ensure backend can be imported
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from main import app
import httpx

# Configure logging capture
log_records = []

class LogCaptureHandler(logging.Handler):
    def emit(self, record):
        log_records.append(self.format(record))

capture_handler = LogCaptureHandler()
logging.getLogger().addHandler(capture_handler)
logging.getLogger().setLevel(logging.INFO)

SAMPLES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "samples"))
OUTPUTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "outputs"))
os.makedirs(OUTPUTS_DIR, exist_ok=True)

RUN_CONFIGS = [
    {
        "id": "Run 1",
        "name": "report1 (en)",
        "file": "report1_cbc.pdf",
        "language": "English",
        "out_file": "r1_en.json",
        "group": "report1_en",
    },
    {
        "id": "Run 2",
        "name": "report2 (en) - Run 1",
        "file": "report2_critical.pdf",
        "language": "English",
        "out_file": "r2_en.json",
        "group": "report2_en",
    },
    {
        "id": "Run 3",
        "name": "report3 (en)",
        "file": "report3_lipid_hba1c.pdf",
        "language": "English",
        "out_file": "r3_en.json",
        "group": "report3_en",
    },
    {
        "id": "Run 4",
        "name": "report3 (Tamil) - Run 1",
        "file": "report3_lipid_hba1c.pdf",
        "language": "Tamil",
        "out_file": "r3_ta.json",
        "group": "report3_ta",
    },
    {
        "id": "Run 5",
        "name": "report3 (Hindi)",
        "file": "report3_lipid_hba1c.pdf",
        "language": "Hindi",
        "out_file": "r3_hi.json",
        "group": "report3_hi",
    },
    {
        "id": "Run 6",
        "name": "report2 (en) - Run 2",
        "file": "report2_critical.pdf",
        "language": "English",
        "out_file": "r2_en_run2.json",
        "group": "report2_en",
    },
    {
        "id": "Run 7",
        "name": "report2 (en) - Run 3",
        "file": "report2_critical.pdf",
        "language": "English",
        "out_file": "r2_en_run3.json",
        "group": "report2_en",
    },
    {
        "id": "Run 8",
        "name": "report3 (Tamil) - Run 2",
        "file": "report3_lipid_hba1c.pdf",
        "language": "Tamil",
        "out_file": "r3_ta_run2.json",
        "group": "report3_ta",
    },
    {
        "id": "Run 9",
        "name": "report3 (Tamil) - Run 3",
        "file": "report3_lipid_hba1c.pdf",
        "language": "Tamil",
        "out_file": "r3_ta_run3.json",
        "group": "report3_ta",
    },
]


async def run_single_test(client: httpx.AsyncClient, config: dict):
    pdf_path = os.path.join(SAMPLES_DIR, config["file"])
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    print(f"\n==================================================")
    print(f"Executing {config['id']}: {config['name']} ({config['file']}, {config['language']})")
    print(f"==================================================")

    log_records.clear()
    start_time = time.time()

    # Step 1: Upload (re-upload before every run)
    with open(pdf_path, "rb") as f:
        files = {"file": (config["file"], f, "application/pdf")}
        upload_resp = await client.post("/api/upload", files=files)

    if upload_resp.status_code != 200:
        print(f"UPLOAD FAILED ({upload_resp.status_code}): {upload_resp.text}")
        sys.exit(1)

    upload_data = upload_resp.json()
    temp_file_path = upload_data["file_path"]
    filename = upload_data["filename"]

    # Step 2: Analyze
    analyze_payload = {
        "file_path": temp_file_path,
        "filename": filename,
        "language": config["language"],
    }

    analyze_resp = await client.post("/api/analyze", json=analyze_payload)
    elapsed = time.time() - start_time

    if analyze_resp.status_code != 200:
        print(f"ANALYZE FAILED ({analyze_resp.status_code}): {analyze_resp.text}")
        sys.exit(1)

    result_json = analyze_resp.json()
    data = result_json.get("data", {})

    # Detect provider from logs
    provider = "Google Gemini 2.5 Flash"
    for log_msg in log_records:
        if "Groq fallback: using" in log_msg or "qwen" in log_msg:
            provider = "Groq (qwen3.6-27b fallback)"
        elif "Groq reasoning fallback" in log_msg or "gpt-oss-120b" in log_msg:
            provider = "Groq (gpt-oss-120b fallback)"

    # Save to outputs
    out_path = os.path.join(OUTPUTS_DIR, config["out_file"])
    with open(out_path, "w", encoding="utf-8") as out_f:
        json.dump(result_json, out_f, ensure_ascii=False, indent=2)

    print(f"Saved output to: {out_path}")
    print(f"Provider: {provider} | Duration: {elapsed:.2f}s | Retry count: {data.get('retry_count', 0)}")

    return {
        "config": config,
        "elapsed": elapsed,
        "provider": provider,
        "data": data,
        "full_response": result_json,
    }


def print_run_details(res: dict):
    cfg = res["config"]
    data = res["data"]
    print("\n" + "=" * 75)
    print(f"{cfg['id']}: {cfg['name']}")
    print(f"File: {cfg['file']} | Language: {cfg['language']} | Time: {res['elapsed']:.2f}s | Provider: {res['provider']}")
    print("=" * 75)

    test_results = data.get("test_results", [])

    # 1. Parameter Table
    print("\n1. Parameter Table:")
    print(f"  {'parameter':<28} | {'llm_status':<17} | {'final status':<18} | {'status_source':<14} | {'range_source':<12} | {'critical'}")
    print("  " + "-" * 105)
    for t in test_results:
        param = str(t.get("parameter", "—"))[:27]
        llm_st = str(t.get("llm_status", "—"))[:16]
        fin_st = str(t.get("status", "—"))[:17]
        st_src = str(t.get("status_source", "—"))[:13]
        rng_src = str(t.get("range_source", "—"))[:11]
        crit = str(t.get("critical", False))
        print(f"  {param:<28} | {llm_st:<17} | {fin_st:<18} | {st_src:<14} | {rng_src:<12} | {crit}")

    # 2. Emergency Signs (full text)
    print("\n2. Emergency Signs (full text):")
    em_signs = data.get("emergency_signs", [])
    if not em_signs:
        print("  [] (None)")
    else:
        for idx, sign in enumerate(em_signs, 1):
            print(f"  [{idx}] {sign}")

    # 3. Mentioned Conditions
    print("\n3. Mentioned Conditions:")
    mc = data.get("mentioned_conditions", [])
    print(f"  {mc if mc else '[] (None)'}")

    # 4. Safety Flags
    print("\n4. Safety Flags:")
    flags = data.get("safety_flags", [])
    if not flags:
        print("  [] (No safety flags)")
    else:
        for f in flags:
            print(f"  - [{f.get('type')}] in {f.get('field')}: {f.get('detail')}")

    # 5. Hallucination Counts
    print("\n5. Hallucination Counts:")
    counts = data.get("hallucination_counts", {})
    print(f"  {counts}")

    # 6. Retry Count
    print("\n6. Retry Count:")
    print(f"  retry_count: {data.get('retry_count', 0)}")

    # 7. Step 5 Output (Meaning vs Status Discrepancies)
    print("\n7. Step 5 Output (Rows where final status != llm_status):")
    discrepancies = [t for t in test_results if t.get("status") != t.get("llm_status")]
    if not discrepancies:
        print("  None (all final statuses match llm_status)")
    else:
        print(f"  {'parameter':<25} | {'llm_status':<15} | {'final status':<18} | meaning")
        print("  " + "-" * 90)
        for t in discrepancies:
            param = str(t.get("parameter", "—"))[:24]
            llm_st = str(t.get("llm_status", "—"))[:14]
            fin_st = str(t.get("status", "—"))[:17]
            meaning = str(t.get("meaning", "—"))
            print(f"  {param:<25} | {llm_st:<15} | {fin_st:<18} | {meaning}")


def print_variability_tables(results: list[dict]):
    print("\n\n" + "#" * 80)
    print("VARIABILITY COMPARISON BETWEEN REPEATED RUNS OF THE SAME REPORT")
    print("#" * 80)

    # 1. Report 2 (English) Runs
    r2_runs = [r for r in results if r["config"]["group"] == "report2_en"]
    print("\n" + "=" * 80)
    print("REPORT 2 (ENGLISH) - COMPARISON OF 3 RUNS")
    print("=" * 80)

    # Compare metadata
    print(f"\n{'Run ID':<10} | {'Duration':<10} | {'Retry Count':<12} | {'Emergency Signs Count':<22} | {'Mentioned Conditions':<22} | {'Unsupported Diagnoses'}")
    print("-" * 95)
    for r in r2_runs:
        data = r["data"]
        em_cnt = len(data.get("emergency_signs", []))
        mc_cnt = len(data.get("mentioned_conditions", []))
        unsupported_cnt = data.get("hallucination_counts", {}).get("unsupported_diagnoses", 0)
        print(f"{r['config']['id']:<10} | {r['elapsed']:<9.2f}s | {data.get('retry_count', 0):<12} | {em_cnt:<22} | {str(data.get('mentioned_conditions', [])):<22} | {unsupported_cnt}")

    # Compare parameters
    # Collect all parameters across the runs
    all_params_r2 = []
    for r in r2_runs:
        for t in r["data"].get("test_results", []):
            p = t.get("parameter", "")
            if p and p not in all_params_r2:
                all_params_r2.append(p)

    print(f"\nParameter Status Consistency across Runs (Format: llm_status -> final_status [status_source]):")
    print(f"{'Parameter':<28} | {'Run 2 (Attempt 1)':<24} | {'Run 6 (Attempt 2)':<24} | {'Run 7 (Attempt 3)':<24}")
    print("-" * 105)
    for p in all_params_r2:
        cols = []
        for r in r2_runs:
            match = next((t for t in r["data"].get("test_results", []) if t.get("parameter") == p), None)
            if match:
                cols.append(f"{match.get('llm_status')}->{match.get('status')} [{match.get('status_source')}]")
            else:
                cols.append("NOT FOUND")
        print(f"{p:<28} | {cols[0]:<24} | {cols[1]:<24} | {cols[2]:<24}")

    print("\nEmergency Signs across Report 2 Runs:")
    for r in r2_runs:
        print(f"  {r['config']['id']} ({r['config']['name']}):")
        for s in r["data"].get("emergency_signs", []):
            print(f"    * {s}")

    # 2. Report 3 (Tamil) Runs
    r3_runs = [r for r in results if r["config"]["group"] == "report3_ta"]
    print("\n" + "=" * 80)
    print("REPORT 3 (TAMIL) - COMPARISON OF 3 RUNS")
    print("=" * 80)

    print(f"\n{'Run ID':<10} | {'Duration':<10} | {'Retry Count':<12} | {'Emergency Signs Count':<22} | {'Mentioned Conditions':<22} | {'Unsupported Diagnoses'}")
    print("-" * 95)
    for r in r3_runs:
        data = r["data"]
        em_cnt = len(data.get("emergency_signs", []))
        unsupported_cnt = data.get("hallucination_counts", {}).get("unsupported_diagnoses", 0)
        print(f"{r['config']['id']:<10} | {r['elapsed']:<9.2f}s | {data.get('retry_count', 0):<12} | {em_cnt:<22} | {str(data.get('mentioned_conditions', [])):<22} | {unsupported_cnt}")

    all_params_r3 = []
    for r in r3_runs:
        for t in r["data"].get("test_results", []):
            p = t.get("parameter", "")
            if p and p not in all_params_r3:
                all_params_r3.append(p)

    print(f"\nParameter Status Consistency across Runs (Format: llm_status -> final_status [status_source]):")
    print(f"{'Parameter':<28} | {'Run 4 (Attempt 1)':<24} | {'Run 8 (Attempt 2)':<24} | {'Run 9 (Attempt 3)':<24}")
    print("-" * 105)
    for p in all_params_r3:
        cols = []
        for r in r3_runs:
            match = next((t for t in r["data"].get("test_results", []) if t.get("parameter") == p), None)
            if match:
                cols.append(f"{match.get('llm_status')}->{match.get('status')} [{match.get('status_source')}]")
            else:
                cols.append("NOT FOUND")
        print(f"{p:<28} | {cols[0]:<24} | {cols[1]:<24} | {cols[2]:<24}")

    print("\nEmergency Signs across Report 3 (Tamil) Runs:")
    for r in r3_runs:
        print(f"  {r['config']['id']} ({r['config']['name']}):")
        signs = r["data"].get("emergency_signs", [])
        if not signs:
            print("    * [] (None)")
        for s in signs:
            print(f"    * {s}")

    print("\nSafety Flags across Report 3 (Tamil) Runs:")
    for r in r3_runs:
        print(f"  {r['config']['id']} ({r['config']['name']}):")
        sflags = r["data"].get("safety_flags", [])
        if not sflags:
            print("    * [] (None)")
        for sf in sflags:
            print(f"    * [{sf.get('type')}] {sf.get('field')}: {sf.get('detail')}")


async def main():
    results = []
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://testserver",
        timeout=300.0,
    ) as client:
        for cfg in RUN_CONFIGS:
            res = await run_single_test(client, cfg)
            results.append(res)

    print("\n\n" + "#" * 80)
    print("DETAILED INDIVIDUAL RUN OUTPUTS (STEPS 5 & 6)")
    print("#" * 80)

    for res in results:
        print_run_details(res)

    print_variability_tables(results)


if __name__ == "__main__":
    asyncio.run(main())
