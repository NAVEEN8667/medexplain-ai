"""
compute_status_accuracy.py - Computes accuracy and confusion matrices of LLM vs Rule-based status.
Reads testing/measured/status_ground_truth.csv.
If any expected_status is blank, it prints the count of blank entries and exits.
"""

import sys
import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = REPO_ROOT / "testing" / "measured" / "status_ground_truth.csv"


def normalize_status(status: str) -> str:
    s = status.strip().lower()
    if s == "normal":
        return "Normal"
    elif s in ("mildly abnormal", "seriously abnormal", "abnormal"):
        return "Abnormal"
    return "Unknown"


def main():
    if not CSV_PATH.exists():
        print(f"Error: {CSV_PATH} not found.")
        sys.exit(1)

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    blank_count = sum(1 for r in rows if not r.get("expected_status", "").strip())
    if blank_count > 0:
        print(f"Ground truth incomplete: {blank_count} of {len(rows)} expected_status entries are blank.")
        print(f"Please fill 'expected_status' (Normal or Abnormal) in {CSV_PATH} before running accuracy calculation.")
        sys.exit(0)

    # All filled: compute evaluation
    n = len(rows)
    llm_correct = 0
    final_correct = 0

    # Confusion matrix structures: {expected: {predicted: count}}
    classes = ["Normal", "Abnormal"]
    cm_llm = {e: {p: 0 for p in classes} for e in classes}
    cm_final = {e: {p: 0 for p in classes} for e in classes}

    differing_rows = []

    for r in rows:
        exp = normalize_status(r["expected_status"])
        llm = normalize_status(r["llm_status"])
        final = normalize_status(r["final_status"])

        if exp in classes and llm in classes:
            cm_llm[exp][llm] += 1
            if exp == llm:
                llm_correct += 1

        if exp in classes and final in classes:
            cm_final[exp][final] += 1
            if exp == final:
                final_correct += 1

        # Check if raw or normalized status differed
        if r["llm_status"].strip() != r["final_status"].strip():
            differing_rows.append({
                "report": r["report"],
                "parameter": r["parameter"],
                "value": r["value"],
                "normal_range": r["normal_range_in_report"],
                "llm_status": r["llm_status"],
                "final_status": r["final_status"],
                "expected_status": r["expected_status"],
                "llm_matched": (llm == exp),
                "final_matched": (final == exp),
            })

    acc_llm = (llm_correct / n) * 100 if n else 0.0
    acc_final = (final_correct / n) * 100 if n else 0.0

    print("=" * 80)
    print("STATUS ACCURACY EVALUATION REPORT")
    print("=" * 80)
    print(f"Total Evaluated Test Rows: {n}")
    print(f"LLM Status Accuracy:        {acc_llm:.2f}% ({llm_correct}/{n})")
    print(f"Final Status Accuracy:      {acc_final:.2f}% ({final_correct}/{n})")
    print()

    print("Confusion Matrix - LLM Status:")
    print(f"{'Actual \\ Pred':<15} | {'Normal':<10} | {'Abnormal':<10}")
    print("-" * 42)
    for e in classes:
        print(f"{e:<15} | {cm_llm[e]['Normal']:<10} | {cm_llm[e]['Abnormal']:<10}")
    print()

    print("Confusion Matrix - Final Status (with Rule Engine):")
    print(f"{'Actual \\ Pred':<15} | {'Normal':<10} | {'Abnormal':<10}")
    print("-" * 42)
    for e in classes:
        print(f"{e:<15} | {cm_final[e]['Normal']:<10} | {cm_final[e]['Abnormal']:<10}")
    print()

    print(f"Rows where LLM Status and Final Status Differ (Count: {len(differing_rows)}):")
    if differing_rows:
        header = f"{'Report':<6} | {'Parameter':<20} | {'Value':<12} | {'LLM Status':<18} | {'Final Status':<18} | {'Expected':<10} | {'Match'}"
        print(header)
        print("-" * 105)
        for d in differing_rows:
            match_str = "Both" if (d["llm_matched"] and d["final_matched"]) else ("LLM" if d["llm_matched"] else ("Final" if d["final_matched"] else "Neither"))
            print(f"{d['report']:<6} | {d['parameter']:<20} | {d['value']:<12} | {d['llm_status']:<18} | {d['final_status']:<18} | {d['expected_status']:<10} | {match_str}")
    else:
        print("  None (all LLM and Final statuses agreed).")
    print("=" * 80)


if __name__ == "__main__":
    main()
