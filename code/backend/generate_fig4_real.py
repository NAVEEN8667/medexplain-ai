"""
generate_fig4_real.py – Generate Figure 4 from real empirical measurements.
Reads testing/measured/latency_readability.csv and saves to figures/ and testing/.
"""

import os
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

BACKEND_DIR = Path(__file__).resolve().parent
REPO_ROOT = BACKEND_DIR.parent.parent
CSV_PATH = REPO_ROOT / "testing" / "measured" / "latency_readability.csv"
FIGURES_DIR = REPO_ROOT / "figures"
TESTING_DIR = REPO_ROOT / "testing"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
TESTING_DIR.mkdir(parents=True, exist_ok=True)

def generate():
    if not CSV_PATH.exists():
        print(f"Error: {CSV_PATH} not found. Run measure_real.py first.")
        return

    rows = []
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if not r.get("error") and r.get("ocr_s") and r.get("llm_s"):
                try:
                    rows.append({
                        "filename": r["filename"],
                        "ocr": float(r["ocr_s"]),
                        "llm": float(r["llm_s"]),
                        "total": float(r.get("total_s") or (float(r["ocr_s"]) + float(r["llm_s"]))),
                        "tier": r.get("tier", "gemini")
                    })
                except ValueError:
                    continue

    if not rows:
        print("No valid rows found in CSV.")
        return

    n_docs = len(rows)
    docs = [f"D{i+1}" for i in range(n_docs)]
    ocr_times = [r["ocr"] for r in rows]
    llm_times = [r["llm"] for r in rows]
    total_times = [r["total"] for r in rows]

    # Plot formatting for IEEE Publication Standard
    plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
    plt.rcParams['font.family'] = 'sans-serif'

    fig_w = max(11, n_docs * 0.45)
    fig, ax = plt.subplots(figsize=(fig_w, 6), dpi=300)

    x = np.arange(n_docs)
    width = 0.60

    color_ocr = '#2B4C7E'      # Deep Navy / Steel Blue
    color_llm = '#E67E22'      # Warm Amber / Coral Orange

    rects1 = ax.bar(x, ocr_times, width, label='EasyOCR Extraction Time', color=color_ocr, edgecolor='black', linewidth=0.8)
    rects2 = ax.bar(x, llm_times, width, bottom=ocr_times, label='AI Inference Time', color=color_llm, edgecolor='black', linewidth=0.8)

    ax.set_ylabel('Time (seconds)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Document Sample', fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(docs, fontsize=9 if n_docs > 15 else 11, fontweight='bold')
    max_val = max(total_times) if total_times else 80
    ax.set_ylim(0, max_val * 1.18)
    ax.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
    ax.set_axisbelow(True)

    for i in range(n_docs):
        ocr_v = ocr_times[i]
        llm_v = llm_times[i]
        tot_v = total_times[i]
        
        if ocr_v > 4:
            ax.text(x[i], ocr_v / 2, f"{ocr_v:.1f}s", ha='center', va='center', color='white', fontsize=7.5 if n_docs > 15 else 9, fontweight='bold')
        if llm_v > 4:
            ax.text(x[i], ocr_v + (llm_v / 2), f"{llm_v:.1f}s", ha='center', va='center', color='white', fontsize=7.5 if n_docs > 15 else 9, fontweight='bold')
        ax.text(x[i], tot_v + (max_val * 0.015), f"{tot_v:.1f}s", ha='center', va='bottom', color='black', fontsize=8 if n_docs > 15 else 9.5, fontweight='bold')

    ax.legend(loc='upper right', frameon=True, framealpha=0.9, edgecolor='gray', fontsize=10)

    caption_text = f"Fig. 4. Empirical processing latency across {n_docs} scanned discharge-summary images, showing EasyOCR extraction time and AI inference time per document."
    plt.figtext(0.5, 0.02, caption_text, wrap=True, horizontalalignment='center', fontsize=10, fontweight='bold', style='italic')

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.14)

    fig4_path1 = FIGURES_DIR / "Fig4_Processing_Latency.png"
    fig4_path2 = TESTING_DIR / "fig4_processing_latency.png"
    eval_path = TESTING_DIR / "evaluation_result.png"

    plt.savefig(fig4_path1, dpi=300, bbox_inches='tight')
    plt.savefig(fig4_path2, dpi=300, bbox_inches='tight')
    plt.savefig(eval_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Fig 4 successfully saved to:\n  - {fig4_path1}\n  - {fig4_path2}\n  - {eval_path}")

if __name__ == "__main__":
    generate()
