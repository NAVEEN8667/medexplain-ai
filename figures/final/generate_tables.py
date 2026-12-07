"""
generate_tables.py - Generates publication tables T1, T2, T3, T4 in CSV and Markdown formats.
Reads strictly from real artifacts: latency_readability.csv, ai/*.json, fallback_injection_results.json.
"""

import csv
import json
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MEASURED_DIR = REPO_ROOT / "testing" / "measured"
FINAL_DIR = REPO_ROOT / "figures" / "final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)

CSV_PATH = MEASURED_DIR / "latency_readability.csv"
AI_DIR = MEASURED_DIR / "ai"
FAULT_PATH = MEASURED_DIR / "fallback_injection_results.json"


def calc_stats(values):
    arr = np.array(values)
    q25 = np.percentile(arr, 25)
    q75 = np.percentile(arr, 75)
    return {
        "median": round(float(np.median(arr)), 2),
        "iqr": round(float(q75 - q25), 2),
        "min": round(float(np.min(arr)), 2),
        "max": round(float(np.max(arr)), 2),
    }


def main():
    # -------------------------------------------------------------------------
    # Table 1: Per-Stage Latency (N=30)
    # -------------------------------------------------------------------------
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    ocr_s = [float(r["ocr_s"]) for r in rows]
    clean_s = [float(r["clean_s"]) for r in rows]
    llm_s = [float(r["llm_s"]) for r in rows]
    total_s = [float(r["total_s"]) for r in rows]

    t1_data = [
        {"stage": "EasyOCR Text Extraction", "unit": "seconds", **calc_stats(ocr_s)},
        {"stage": "Text Cleaning & Normalization", "unit": "seconds", **calc_stats(clean_s)},
        {"stage": "AI Inference (LLM)", "unit": "seconds", **calc_stats(llm_s)},
        {"stage": "Total End-to-End Pipeline", "unit": "seconds", **calc_stats(total_s)},
    ]

    # Save T1 CSV
    t1_csv = FINAL_DIR / "table1_per_stage_latency.csv"
    with open(t1_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["stage", "unit", "median", "iqr", "min", "max"])
        writer.writeheader()
        writer.writerows(t1_data)

    # Save T1 MD
    t1_md = FINAL_DIR / "table1_per_stage_latency.md"
    with open(t1_md, "w", encoding="utf-8") as f:
        f.write("# Table 1: Per-Stage Processing Latency (N = 30 Discharge Summaries)\n\n")
        f.write("| Pipeline Stage | Unit | Median | IQR (Q3 - Q1) | Min | Max |\n")
        f.write("|---|---|---|---|---|---|\n")
        for row in t1_data:
            f.write(f"| {row['stage']} | {row['unit']} | {row['median']:.2f} | {row['iqr']:.2f} | {row['min']:.2f} | {row['max']:.2f} |\n")
        f.write("\n*Data source: `testing/measured/latency_readability.csv`. Measured via `time.perf_counter()` on 30 sampled documents.*\n")

    # -------------------------------------------------------------------------
    # Table 2: Per-Tier Metrics Breakdown
    # -------------------------------------------------------------------------
    t2_data = []
    for tier, name in [("gemini", "Tier 1: Gemini 2.5 Flash"), ("gpt-oss", "Tier 3: GPT-OSS 120b Reasoning")]:
        sub = [r for r in rows if r["tier"] == tier]
        n_sub = len(sub)
        llm_stat = calc_stats([float(r["llm_s"]) for r in sub])
        fkgl_stat = calc_stats([float(r["fkgl_ai"]) for r in sub])
        fres_stat = calc_stats([float(r["fres_ai"]) for r in sub])
        fkgl_orig_stat = calc_stats([float(r["fkgl_orig"]) for r in sub])
        fres_orig_stat = calc_stats([float(r["fres_orig"]) for r in sub])

        t2_data.append({
            "tier": name,
            "n": n_sub,
            "llm_s_median": llm_stat["median"],
            "llm_s_iqr": llm_stat["iqr"],
            "fkgl_ai_median": fkgl_stat["median"],
            "fkgl_ai_iqr": fkgl_stat["iqr"],
            "fres_ai_median": fres_stat["median"],
            "fres_ai_iqr": fres_stat["iqr"],
            "fkgl_orig_median": fkgl_orig_stat["median"],
            "fkgl_orig_iqr": fkgl_orig_stat["iqr"],
            "fres_orig_median": fres_orig_stat["median"],
            "fres_orig_iqr": fres_orig_stat["iqr"],
        })

    # Save T2 CSV
    t2_csv = FINAL_DIR / "table2_per_tier.csv"
    with open(t2_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "tier", "n", "llm_s_median", "llm_s_iqr",
            "fkgl_ai_median", "fkgl_ai_iqr", "fres_ai_median", "fres_ai_iqr",
            "fkgl_orig_median", "fkgl_orig_iqr", "fres_orig_median", "fres_orig_iqr"
        ])
        writer.writeheader()
        writer.writerows(t2_data)

    # Save T2 MD
    t2_md = FINAL_DIR / "table2_per_tier.md"
    with open(t2_md, "w", encoding="utf-8") as f:
        f.write("# Table 2: Per-Tier Inference Latency and Readability Metrics\n\n")
        f.write("| Inference Tier | N | LLM Latency (s) Median (IQR) | FKGL AI Output Median (IQR) | FRES AI Output Median (IQR) | Baseline FKGL Median (IQR) | Baseline FRES Median (IQR) |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for row in t2_data:
            f.write(f"| {row['tier']} | {row['n']} | {row['llm_s_median']:.2f} ({row['llm_s_iqr']:.2f}) | {row['fkgl_ai_median']:.2f} ({row['fkgl_ai_iqr']:.2f}) | {row['fres_ai_median']:.2f} ({row['fres_ai_iqr']:.2f}) | {row['fkgl_orig_median']:.2f} ({row['fkgl_orig_iqr']:.2f}) | {row['fres_orig_median']:.2f} ({row['fres_orig_iqr']:.2f}) |\n")
        f.write("\n*Data source: `testing/measured/latency_readability.csv`. Tier 2 (Qwen) was bypassed due to model ID configuration in the 30-image run.*\n")

    # -------------------------------------------------------------------------
    # Table 3: Grounding & Safety Counts (N=30)
    # -------------------------------------------------------------------------
    ai_files = sorted(AI_DIR.glob("*.json"))
    tot_unsupported_numbers = 0
    tot_invented_tests = 0
    tot_unsupported_diagnoses = 0
    docs_affected_numbers = 0
    docs_affected_tests = 0
    docs_affected_diagnoses = 0
    docs_with_any_flag = 0

    for f_path in ai_files:
        with open(f_path, encoding="utf-8") as fp:
            d = json.load(fp)
        flags = d.get("safety_flags", [])
        u_num = sum(1 for fl in flags if fl.get("type") == "unsupported_number")
        i_test = sum(1 for fl in flags if fl.get("type") == "invented_test")
        u_diag = sum(1 for fl in flags if fl.get("type") == "unsupported_diagnosis")

        tot_unsupported_numbers += u_num
        tot_invented_tests += i_test
        tot_unsupported_diagnoses += u_diag

        if u_num > 0:
            docs_affected_numbers += 1
        if i_test > 0:
            docs_affected_tests += 1
        if u_diag > 0:
            docs_affected_diagnoses += 1
        if len(flags) > 0:
            docs_with_any_flag += 1

    t3_data = [
        {"metric": "Unsupported Numbers (unsupported_numbers)", "total_count": tot_unsupported_numbers, "documents_affected": f"{docs_affected_numbers} / 30", "percent_affected": f"{docs_affected_numbers/30*100:.1f}%"},
        {"metric": "Invented Lab Tests (invented_tests)", "total_count": tot_invented_tests, "documents_affected": f"{docs_affected_tests} / 30", "percent_affected": f"{docs_affected_tests/30*100:.1f}%"},
        {"metric": "Unsupported Diagnoses (unsupported_diagnoses)", "total_count": tot_unsupported_diagnoses, "documents_affected": f"{docs_affected_diagnoses} / 30", "percent_affected": f"{docs_affected_diagnoses/30*100:.1f}%"},
        {"metric": "Any Safety Flag Triggered", "total_count": tot_unsupported_numbers + tot_invented_tests + tot_unsupported_diagnoses, "documents_affected": f"{docs_with_any_flag} / 30", "percent_affected": f"{docs_with_any_flag/30*100:.1f}%"},
    ]

    t3_csv = FINAL_DIR / "table3_grounding.csv"
    with open(t3_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["metric", "total_count", "documents_affected", "percent_affected"])
        writer.writeheader()
        writer.writerows(t3_data)

    t3_md = FINAL_DIR / "table3_grounding.md"
    with open(t3_md, "w", encoding="utf-8") as f:
        f.write("# Table 3: Grounding and Safety Validation Counts (N = 30 Documents)\n\n")
        f.write("| Grounding Metric | Total Flag Occurrences | Documents Affected | Percentage Affected |\n")
        f.write("|---|---|---|---|\n")
        for row in t3_data:
            f.write(f"| {row['metric']} | {row['total_count']} | {row['documents_affected']} | {row['percent_affected']} |\n")
        f.write("\n*Data source: `testing/measured/ai/*.json`. All 7 unsupported diagnosis instances flagged the clinical term 'infection' in medical terms explanations.*\n")

    # -------------------------------------------------------------------------
    # Table 4: Injected-Fault Results (Scenario, Expected Tier, Actual Tier, PASS/FAIL)
    # -------------------------------------------------------------------------
    with open(FAULT_PATH, "r", encoding="utf-8") as f:
        fault_results = json.load(f)

    t4_data = []
    for r in fault_results:
        t4_data.append({
            "scenario": f"Scenario {r['scenario']}: {r['name']}",
            "expected_tier": r["expected_tier"],
            "actual_tier": r["actual_tier"],
            "status": r["status"],
        })

    t4_csv = FINAL_DIR / "table4_injected_fault.csv"
    with open(t4_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["scenario", "expected_tier", "actual_tier", "status"])
        writer.writeheader()
        writer.writerows(t4_data)

    t4_md = FINAL_DIR / "table4_injected_fault.md"
    with open(t4_md, "w", encoding="utf-8") as f:
        f.write("# Table 4: Injected-Fault Test Scenarios and Cascading Failover Verification\n\n")
        f.write("| Scenario | Expected Tier | Actual Tier | Status |\n")
        f.write("|---|---|---|---|\n")
        for row in t4_data:
            f.write(f"| {row['scenario']} | {row['expected_tier']} | {row['actual_tier']} | **{row['status']}** |\n")
        f.write("\n*Data source: `testing/measured/fallback_injection_results.json`. Executed via `testing/test_fallback_injection.py` with mock network client injection.*\n")

    print("Tables T1, T2, T3, T4 generated successfully in CSV and Markdown!")


if __name__ == "__main__":
    main()
