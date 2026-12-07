"""
benchmark_ocr_repeat.py - Empirical OCR Repeat Benchmark
Evaluates measurement stability, variance, and order correlation across 30 repeated OCR runs.
"""

import os
import sys
import time
import json
import random
import subprocess
from pathlib import Path

# Ensure UTF-8 output
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(__file__).resolve().parent.parent
DISCHARGE_DIR = REPO_ROOT / "testing" / "discharge_summaries"
SAMPLE_LIST_PATH = REPO_ROOT / "testing" / "measured" / "sample_list.txt"
CSV_OUT_PATH = REPO_ROOT / "testing" / "measured" / "ocr_repeat.csv"
SUMMARY_OUT_PATH = REPO_ROOT / "testing" / "measured" / "ocr_repeat_summary.json"


def get_system_load():
    """Get system CPU load percentage and running process count on Windows."""
    try:
        ps_cmd = "(Get-CimInstance Win32_Processor).LoadPercentage; (Get-Process).Count"
        out = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps_cmd], text=True).strip().split()
        cpu_load = float(out[0])
        proc_count = int(out[1])
        return cpu_load, proc_count
    except Exception as e:
        return 0.0, 0


def main():
    print("=" * 80)
    print("Starting EasyOCR Repeat Benchmark (No API calls)")
    print("=" * 80)

    # 1. System state before start
    cpu_load, proc_count = get_system_load()
    print(f"Pre-benchmark CPU Load:      {cpu_load}%")
    print(f"Pre-benchmark Process Count: {proc_count}")

    # 2. Read sample list
    all_samples = [line.strip() for line in SAMPLE_LIST_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    top_10 = all_samples[:10]
    warmup_file = all_samples[10] if len(all_samples) > 10 else all_samples[0]
    print(f"Benchmarking Top 10 documents: {top_10}")
    print(f"Untimed Warm-up document:      {warmup_file}")

    # 3. Create EasyOCR reader and measure load time
    print("\nInitializing EasyOCR Reader (CPU mode, unaccelerated)...")
    t_load_0 = time.perf_counter()
    import easyocr
    reader = easyocr.Reader(["en"], gpu=False, verbose=False)
    reader_load_time = round(time.perf_counter() - t_load_0, 4)
    print(f"EasyOCR Reader Load Time: {reader_load_time:.4f}s")

    # 4. Untimed warm-up
    warmup_path = DISCHARGE_DIR / warmup_file
    print(f"\nRunning untimed warm-up on {warmup_file}...")
    _ = reader.readtext(str(warmup_path), detail=0, paragraph=True)
    print("Warm-up complete.")

    # 5. Build 30 trials (10 images x 3 repeats) in seeded random order (seed 42)
    trials = []
    for fname in top_10:
        for rep in range(1, 4):
            trials.append({"filename": fname, "repeat": rep})

    rng = random.Random(42)
    rng.shuffle(trials)

    # Initialize CSV
    with open(CSV_OUT_PATH, "w", encoding="utf-8") as f:
        f.write("filename,repeat,order_index,seconds\n")

    timings = []
    print(f"\nExecuting 30 randomized OCR trials (seed=42)...")
    for idx, trial in enumerate(trials, 1):
        fname = trial["filename"]
        rep = trial["repeat"]
        img_path = DISCHARGE_DIR / fname

        t0 = time.perf_counter()
        _ = reader.readtext(str(img_path), detail=0, paragraph=True)
        sec = round(time.perf_counter() - t0, 3)

        trial_record = {
            "filename": fname,
            "repeat": rep,
            "order_index": idx,
            "seconds": sec
        }
        timings.append(trial_record)

        # Write to CSV immediately
        with open(CSV_OUT_PATH, "a", encoding="utf-8") as f:
            f.write(f"{fname},{rep},{idx},{sec}\n")

        print(f"  [{idx:>2}/30] {fname} (rep {rep}) -> {sec:.3f}s")

    # 6. Statistical Analysis
    import numpy as np
    from scipy import stats

    all_secs = np.array([t["seconds"] for t in timings])
    all_orders = np.array([t["order_index"] for t in timings])

    # Per-image medians
    per_image_medians = {}
    for fname in top_10:
        doc_secs = [t["seconds"] for t in timings if t["filename"] == fname]
        per_image_medians[fname] = round(float(np.median(doc_secs)), 3)

    # Overall metrics
    overall_median = round(float(np.median(all_secs)), 3)
    q25 = float(np.percentile(all_secs, 25))
    q75 = float(np.percentile(all_secs, 75))
    iqr = round(float(q75 - q25), 3)
    min_sec = round(float(np.min(all_secs)), 3)
    max_sec = round(float(np.max(all_secs)), 3)

    # Spearman correlation of seconds vs order_index
    sp_corr = stats.spearmanr(all_orders, all_secs)
    spearman_rho = round(float(sp_corr.statistic), 4)
    spearman_p = float(sp_corr.pvalue)

    summary = {
        "pre_benchmark_cpu_load_percent": cpu_load,
        "pre_benchmark_process_count": proc_count,
        "reader_load_time_seconds": reader_load_time,
        "overall_median_seconds": overall_median,
        "iqr_seconds": iqr,
        "q25_seconds": round(q25, 3),
        "q75_seconds": round(q75, 3),
        "min_seconds": min_sec,
        "max_seconds": max_sec,
        "spearman_rho_vs_order": spearman_rho,
        "spearman_p_vs_order": spearman_p,
        "per_image_medians": per_image_medians
    }

    with open(SUMMARY_OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 80)
    print("OCR REPEAT BENCHMARK SUMMARY")
    print("=" * 80)
    print(f"EasyOCR Reader Load Time:     {reader_load_time:.4f}s")
    print(f"Overall Median:               {overall_median:.3f}s")
    print(f"IQR (Q3 - Q1):                {iqr:.3f}s (Q25={q25:.3f}s, Q75={q75:.3f}s)")
    print(f"Range (Min - Max):            {min_sec:.3f}s - {max_sec:.3f}s")
    print(f"Spearman rho vs Order:        {spearman_rho:.4f} (p = {spearman_p:.4e})")
    print("\nPer-Image Median Latencies (seconds):")
    for fn, med in per_image_medians.items():
        print(f"  - {fn:<42}: {med:.3f}s")
    print("=" * 80)
    print(f"Timings saved to: {CSV_OUT_PATH}")
    print(f"Summary saved to: {SUMMARY_OUT_PATH}")


if __name__ == "__main__":
    main()
