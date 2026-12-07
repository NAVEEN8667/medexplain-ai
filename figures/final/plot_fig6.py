"""
plot_fig6.py - Generates Figure 6: Readability Improvement Analysis
Reads strictly from:
- testing/measured/latency_readability.csv
Wilcoxon exact p-values verified against testing/measured/DIAGNOSIS.md.
"""

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MEASURED_DIR = REPO_ROOT / "testing" / "measured"
FINAL_DIR = REPO_ROOT / "figures" / "final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = FINAL_DIR / "Fig6_Readability.png"

def calc_stats(arr):
    q25 = np.percentile(arr, 25)
    q75 = np.percentile(arr, 75)
    return {
        "median": float(np.median(arr)),
        "iqr": float(q75 - q25),
        "q25": float(q25),
        "q75": float(q75)
    }

def main():
    csv_path = MEASURED_DIR / "latency_readability.csv"
    df = pd.read_csv(csv_path)
    assert len(df) == 30, f"Expected 30 rows, got {len(df)}"

    fkgl_orig = df["fkgl_orig"].values
    fkgl_ai = df["fkgl_ai"].values
    fres_orig = df["fres_orig"].values
    fres_ai = df["fres_ai"].values

    fkgl_orig_stats = calc_stats(fkgl_orig)
    fkgl_ai_stats = calc_stats(fkgl_ai)
    fres_orig_stats = calc_stats(fres_orig)
    fres_ai_stats = calc_stats(fres_ai)

    # 7.2 in wide, 4.0 in high
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 4.0), dpi=300)
    plt.subplots_adjust(wspace=0.28)

    plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
    plt.rcParams['font.size'] = 8.5

    # -------------------------------------------------------------------------
    # Panel (a): FKGL Paired Slopes (N=30)
    # -------------------------------------------------------------------------
    for o, a in zip(fkgl_orig, fkgl_ai):
        ax1.plot([1, 2], [o, a], color="#94A3B8", alpha=0.45, linewidth=1.1, zorder=2)
        ax1.scatter([1, 2], [o, a], color="#475569", alpha=0.55, s=18, zorder=3)

    # Thick median trend line
    ax1.plot(
        [1, 2], [fkgl_orig_stats["median"], fkgl_ai_stats["median"]],
        color="#DC2626", linewidth=2.8, linestyle="-", marker='o', markersize=6,
        zorder=5
    )

    # Callouts above / below distributions
    ax1.text(
        1.0, 14.8,
        f"Median: {fkgl_orig_stats['median']:.2f}\nIQR: {fkgl_orig_stats['iqr']:.2f}",
        ha='center', va='bottom', fontsize=7.0, fontweight='bold', color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6)
    )
    ax1.text(
        2.0, 11.2,
        f"Median: {fkgl_ai_stats['median']:.2f}\nIQR: {fkgl_ai_stats['iqr']:.2f}",
        ha='center', va='bottom', fontsize=7.0, fontweight='bold', color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6)
    )

    # Wilcoxon exact test badge at bottom center
    ax1.text(
        1.5, 8.0,
        "Wilcoxon Signed-Rank Test\nW = 0.0 (30/30 pairs improved)\nExact p = 1.86 × 10⁻⁹",
        ha='center', va='bottom', fontsize=6.8, fontweight='bold', color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF2F2", edgecolor="#FECACA", lw=0.7)
    )

    ax1.set_xlim(0.65, 2.35)
    ax1.set_ylim(7.5, 16.0)
    ax1.set_xticks([1, 2])
    ax1.set_xticklabels(["Original OCR Text", "AI Output (Simplified)"], fontsize=8.0, fontweight='bold')
    ax1.set_ylabel("Flesch-Kincaid Grade Level (FKGL)", fontsize=8.2, fontweight='bold', color="#0F172A")
    ax1.set_title("(a) Reading Grade Level Reduction\n(Lower = Simpler to Read)", fontsize=8.6, fontweight='bold', pad=8, color="#0F172A")
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    ax1.set_axisbelow(True)

    # -------------------------------------------------------------------------
    # Panel (b): FRES Paired Slopes (N=30)
    # -------------------------------------------------------------------------
    for o, a in zip(fres_orig, fres_ai):
        ax2.plot([1, 2], [o, a], color="#94A3B8", alpha=0.45, linewidth=1.1, zorder=2)
        ax2.scatter([1, 2], [o, a], color="#475569", alpha=0.55, s=18, zorder=3)

    # Thick median trend line
    ax2.plot(
        [1, 2], [fres_orig_stats["median"], fres_ai_stats["median"]],
        color="#16A34A", linewidth=2.8, linestyle="-", marker='o', markersize=6,
        zorder=5
    )

    # Callouts for panel (b)
    ax2.text(
        1.0, 36.5,
        f"Median: {fres_orig_stats['median']:.2f}\nIQR: {fres_orig_stats['iqr']:.2f}",
        ha='center', va='bottom', fontsize=7.0, fontweight='bold', color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6)
    )
    ax2.text(
        2.0, 60.0,
        f"Median: {fres_ai_stats['median']:.2f}\nIQR: {fres_ai_stats['iqr']:.2f}",
        ha='center', va='bottom', fontsize=7.0, fontweight='bold', color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6)
    )

    # Wilcoxon exact test badge placed cleanly in open upper-left region
    ax2.text(
        0.72, 57.0,
        "Wilcoxon Signed-Rank Test\nW = 0.0 (30/30 pairs improved)\nExact p = 1.86 × 10⁻⁹",
        ha='left', va='top', fontsize=6.8, fontweight='bold', color="#166534",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#F0FDF4", edgecolor="#BBF7D0", lw=0.7)
    )

    ax2.set_xlim(0.65, 2.35)
    ax2.set_ylim(14.0, 66.0)
    ax2.set_xticks([1, 2])
    ax2.set_xticklabels(["Original OCR Text", "AI Output (Simplified)"], fontsize=8.0, fontweight='bold')
    ax2.set_ylabel("Flesch Reading Ease Score (FRES)", fontsize=8.2, fontweight='bold', color="#0F172A")
    ax2.set_title("(b) Reading Ease Score Gain\n(Higher = Easier to Read)", fontsize=8.6, fontweight='bold', pad=8, color="#0F172A")
    ax2.grid(axis='y', linestyle='--', alpha=0.4)
    ax2.set_axisbelow(True)

    # Footnote inside figure
    fig.text(
        0.02, 0.015,
        "Footnote: N=30 document pairs from testing/measured/latency_readability.csv. Wilcoxon signed-rank exact p = 1.86e-9 (W = 0.0) for both metrics.\nNote: Original readability scores computed on raw OCR text.",
        ha='left', va='bottom', fontsize=6.2, style='italic', color="#475569"
    )

    plt.tight_layout(rect=[0, 0.06, 1, 0.98])
    plt.savefig(OUT_PNG, dpi=300, facecolor='white')
    plt.close()
    print(f"Generated Figure 6: {OUT_PNG}")

if __name__ == "__main__":
    main()
