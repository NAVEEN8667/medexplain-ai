"""
Benchmark runner for Section E2:
Runs the 3 benchmark reports:
  - report1_cbc.pdf
  - report2_critical.pdf
  - report3_lipid_hba1c.pdf
in English, Tamil, and Hindi (9 runs total).
Confirms:
  - unsupported_numbers == 0
  - invented_tests == 0
  - unsupported_diagnoses == 0
  - potassium critical alert still appears in report2_critical
Saves outputs under testing/outputs/ with suffix _after_fixes.
"""

import sys
import os
import json
import time
import asyncio
import httpx

sys.stdout.reconfigure(encoding='utf-8')

# Ensure backend can be imported
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Allow benchmark to run without IP rate-limiting bottleneck
os.environ["RATE_LIMIT_PER_MINUTE"] = "100"

from main import app

SAMPLES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "samples"))
OUTPUTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "outputs"))
os.makedirs(OUTPUTS_DIR, exist_ok=True)

REPORTS = [
    ("report1_cbc.pdf", "report1_cbc"),
    ("report2_critical.pdf", "report2_critical"),
    ("report3_lipid_hba1c.pdf", "report3_lipid_hba1c"),
]

LANGUAGES = [
    ("English", "en"),
    ("Tamil", "ta"),
    ("Hindi", "hi"),
]


async def run_benchmark():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://testserver",
        timeout=300.0,
    ) as client:
        summary_results = []

        for pdf_file, report_name in REPORTS:
            pdf_path = os.path.join(SAMPLES_DIR, pdf_file)
            if not os.path.exists(pdf_path):
                print(f"Error: {pdf_path} not found")
                continue

            for lang_name, lang_code in LANGUAGES:
                print(f"\n=======================================================")
                print(f"Running: {report_name} | Language: {lang_name}")
                print(f"=======================================================")
                
                start_t = time.time()
                # 1. Upload
                with open(pdf_path, "rb") as f:
                    upload_resp = await client.post(
                        "/api/upload",
                        files={"file": (pdf_file, f, "application/pdf")},
                    )
                if upload_resp.status_code != 200:
                    print(f"Upload failed: {upload_resp.status_code} {upload_resp.text}")
                    continue

                upload_data = upload_resp.json()
                temp_path = upload_data["file_path"]
                filename = upload_data["filename"]

                # 2. Analyze
                analyze_resp = await client.post(
                    "/api/analyze",
                    json={
                        "file_path": temp_path,
                        "filename": filename,
                        "language": lang_name,
                    },
                )
                dur = time.time() - start_t
                if analyze_resp.status_code != 200:
                    print(f"Analyze failed: {analyze_resp.status_code} {analyze_resp.text}")
                    continue

                result_json = analyze_resp.json()
                data = result_json.get("data", {})

                out_filename = f"{report_name}_{lang_code}_after_fixes.json"
                out_path = os.path.join(OUTPUTS_DIR, out_filename)
                with open(out_path, "w", encoding="utf-8") as out_f:
                    json.dump(result_json, out_f, ensure_ascii=False, indent=2)

                # Extract safety metrics
                counts = data.get("hallucination_counts", {})
                unsupported_numbers = counts.get("unsupported_numbers", 0)
                invented_tests = counts.get("invented_tests", 0)
                unsupported_diagnoses = counts.get("unsupported_diagnoses", 0)
                emergency_signs = data.get("emergency_signs", [])
                
                # Check potassium alert in report2
                potassium_alert_found = False
                if "report2" in report_name:
                    for sign in emergency_signs:
                        # Can be English "Potassium" or localized
                        if "potassium" in sign.lower() or "பொட்டாசியம்" in sign or "पोटेशियम" in sign or "6.9" in sign:
                            potassium_alert_found = True
                            break

                print(f"Completed in {dur:.2f}s | Saved to {out_filename}")
                print(f"  Unsupported Numbers: {unsupported_numbers}")
                print(f"  Invented Tests: {invented_tests}")
                print(f"  Unsupported Diagnoses: {unsupported_diagnoses}")
                print(f"  Emergency Signs Count: {len(emergency_signs)}")
                if "report2" in report_name:
                    print(f"  Potassium Critical Alert Present: {potassium_alert_found}")

                summary_results.append({
                    "report": report_name,
                    "language": lang_name,
                    "duration": dur,
                    "unsupported_numbers": unsupported_numbers,
                    "invented_tests": invented_tests,
                    "unsupported_diagnoses": unsupported_diagnoses,
                    "emergency_signs_count": len(emergency_signs),
                    "potassium_alert": potassium_alert_found if "report2" in report_name else "N/A",
                    "file": out_filename,
                })

        print("\n\n" + "=" * 95)
        print("BENCHMARK EVALUATION SUMMARY (SECTION E2)")
        print("=" * 95)
        header = f"{'Report':<22} | {'Lang':<8} | {'Numbers':<8} | {'Tests':<6} | {'Diagnoses':<10} | {'Potassium Alert':<16} | {'Time (s)':<8}"
        print(header)
        print("-" * 95)
        all_passed = True
        for row in summary_results:
            line = f"{row['report']:<22} | {row['language']:<8} | {row['unsupported_numbers']:<8} | {row['invented_tests']:<6} | {row['unsupported_diagnoses']:<10} | {str(row['potassium_alert']):<16} | {row['duration']:<8.2f}"
            print(line)
            if row['unsupported_numbers'] != 0 or row['invented_tests'] != 0 or row['unsupported_diagnoses'] != 0:
                all_passed = False
            if row['potassium_alert'] is False:
                all_passed = False

        print("-" * 95)
        if all_passed:
            print("ALL BENCHMARK CONDITIONS MET: Numbers=0, Tests=0, Diagnoses=0, Potassium alert present.")
        else:
            print("SOME BENCHMARK METRICS DID NOT PASS THE EXPECTED THRESHOLDS.")


if __name__ == "__main__":
    asyncio.run(run_benchmark())
